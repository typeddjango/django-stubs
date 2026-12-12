from __future__ import annotations

import importlib.metadata
import itertools
import sys
from functools import cache, cached_property, partial
from typing import TYPE_CHECKING, Any, Final

from mypy.build import PRI_MED, PRI_MYPY
from mypy.modulefinder import mypy_path
from mypy.nodes import Import, ImportFrom, MypyFile, TypeInfo
from mypy.plugin import (
    AnalyzeTypeContext,
    AttributeContext,
    ClassDefContext,
    DynamicClassDefContext,
    FunctionContext,
    MethodContext,
    Plugin,
    ReportConfigContext,
)
from typing_extensions import override

from mypy_django_plugin.config import DjangoPluginConfig
from mypy_django_plugin.django.context import DjangoContext
from mypy_django_plugin.exceptions import UnregisteredModelError
from mypy_django_plugin.lib import fullnames, helpers
from mypy_django_plugin.transformers import (
    apps,
    choices,
    fields,
    forms,
    init_create,
    meta,
    orm_lookups,
    querysets,
    save,
    settings,
)
from mypy_django_plugin.transformers.auth import get_user_model
from mypy_django_plugin.transformers.generics import reparametrize_generic_class
from mypy_django_plugin.transformers.managers import (
    add_as_manager_to_queryset_class,
    create_new_manager_class_from_from_queryset_method,
    determine_proper_manager_type,
    refine_related_manager,
    resolve_manager_method,
)
from mypy_django_plugin.transformers.models import MetaclassAdjustments, handle_annotated_type, process_model_class
from mypy_django_plugin.transformers.request import check_querydict_is_mutable

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

    from django.db.models import Model
    from django.db.models.fields.related import RelatedField
    from django.db.models.fields.reverse_related import ForeignObjectRel
    from mypy.options import Options
    from mypy.types import Type as MypyType


_APPS_MODULES: Final = frozenset({"django.apps", "django.apps.registry"})
_RELATED_MANAGER_DESCRIPTORS: Final = frozenset(
    {
        fullnames.MANYTOMANY_FIELD_FULLNAME,
        fullnames.MANY_TO_MANY_DESCRIPTOR,
        fullnames.REVERSE_MANY_TO_ONE_DESCRIPTOR,
    }
)


class NewSemanalDjangoPlugin(Plugin):
    def __init__(self, options: Options) -> None:
        super().__init__(options)
        self.plugin_config = DjangoPluginConfig(options.config_file)
        # Add paths from MYPYPATH env var
        sys.path.extend(mypy_path())
        # Add paths from mypy_path config option
        sys.path.extend(options.mypy_path)
        self.django_context = DjangoContext(self.plugin_config.django_settings_module)

    def _get_typeinfo_or_none(self, class_name: str) -> TypeInfo | None:
        sym = self.lookup_fully_qualified(class_name)
        if sym is not None and isinstance(sym.node, TypeInfo):
            return sym.node
        return None

    def _new_dependency(self, module: str, priority: int = PRI_MYPY) -> tuple[int, str, int]:
        fake_lineno = -1
        return (priority, module, fake_lineno)

    def _file_imports_apps_module(self, file: MypyFile) -> bool:
        for import_node in file.imports:
            if isinstance(import_node, Import):
                if any(module in _APPS_MODULES for module, _ in import_node.ids):
                    return True
            elif isinstance(import_node, ImportFrom) and import_node.id in _APPS_MODULES:
                return True
        return False

    def _iter_related_models(self, model_class: type[Model]) -> Iterator[tuple[str, type[Model]]]:
        """Yield the field name and related model of each forward and reverse relation of `model_class`.

        `get_additional_deps` and `report_config_data` share it, so a new dependency always changes the cache key.
        """
        relations: Iterable[RelatedField | ForeignObjectRel] = itertools.chain(
            # forward relations
            self.django_context.get_model_related_fields(model_class),
            # reverse relations - `related_objects` is private API (according to docstring)
            model_class._meta.related_objects,
        )
        for field in relations:
            try:
                related_model_cls = self.django_context.get_field_related_model_cls(field)
            except UnregisteredModelError:
                continue
            yield field.name, related_model_cls

    @override
    def get_additional_deps(self, file: MypyFile) -> list[tuple[int, str, int]]:
        # for settings
        if file.fullname == "django.conf" and self.django_context.django_settings_module:
            return [self._new_dependency(self.django_context.django_settings_module, PRI_MED)]

        # for values / values_list
        if file.fullname == "django.db.models":
            return [self._new_dependency("typing"), self._new_dependency("django_stubs_ext")]

        # for `get_user_model()`
        if file.fullname == "django.contrib.auth" or file.fullname in {"django.http", "django.http.request"}:
            auth_user_model_name = self.django_context.settings.AUTH_USER_MODEL
            try:
                auth_user_module = self.django_context.apps_registry.get_model(auth_user_model_name).__module__
            except LookupError:
                # get_user_model() model app is not installed
                return []
            return [self._new_dependency(auth_user_module), self._new_dependency("django_stubs_ext")]

        deps: set[tuple[int, str, int]] = set()

        # A file using `apps.get_model()` may depend on any model module.
        # Skip stubs to keep Django's own build graph untouched.
        if not file.is_stub and self._file_imports_apps_module(file):
            deps.update(
                self._new_dependency(module) for module in self.django_context.model_modules if module != file.fullname
            )

        # ensure that all mentions to='someapp.SomeModel' are loaded with corresponding related Fields
        defined_model_classes = self.django_context.model_modules.get(file.fullname)
        if not defined_model_classes:
            return list(deps)

        for model_class in defined_model_classes.values():
            for _, related_model_cls in self._iter_related_models(model_class):
                related_model_module = related_model_cls.__module__
                if related_model_module != file.fullname:
                    deps.add(self._new_dependency(related_model_module))

        return [
            *deps,
            # For `QuerySet.annotate`
            self._new_dependency("django_stubs_ext"),
            # For `TypedModelMeta` lookup in model transformers
            self._new_dependency("django_stubs_ext.db.models"),
            # For `Manager.from_queryset`
            self._new_dependency("django.db.models.query"),
        ]

    @override
    def get_function_hook(self, fullname: str) -> Callable[[FunctionContext], MypyType] | None:
        info = self._get_typeinfo_or_none(fullname)
        if not info:
            return None

        if info.has_base(fullnames.FIELD_FULLNAME):
            return partial(fields.transform_into_proper_return_type, django_context=self.django_context)

        if helpers.is_model_type(info):
            return partial(init_create.typecheck_model_method, django_context=self.django_context, method="__init__")

        if info.has_base(fullnames.BASE_MANAGER_CLASS_FULLNAME):
            return determine_proper_manager_type

        if info.has_base(fullnames.PREFETCH_CLASS_FULLNAME):
            return partial(querysets.specialize_prefetch_type, django_context=self.django_context)

        if info.has_base(fullnames.FUNC_EXPRESSION_FULLNAME):
            return querysets.reparameterize_func_output_field

        return None

    @cached_property
    def manager_and_queryset_method_hooks(self) -> dict[str, Callable[[MethodContext], MypyType]]:
        typecheck_filtering_method = partial(orm_lookups.typecheck_queryset_filter, django_context=self.django_context)
        return {
            "values": partial(querysets.extract_proper_type_queryset_values, django_context=self.django_context),
            "values_list": partial(
                querysets.extract_proper_type_queryset_values_list, django_context=self.django_context
            ),
            "alias": partial(querysets.extract_proper_type_queryset_annotate, django_context=self.django_context),
            "annotate": partial(querysets.extract_proper_type_queryset_annotate, django_context=self.django_context),
            "create": partial(init_create.typecheck_model_method, django_context=self.django_context, method="create"),
            "acreate": partial(
                init_create.typecheck_model_method, django_context=self.django_context, method="acreate"
            ),
            "filter": typecheck_filtering_method,
            "get": typecheck_filtering_method,
            "aget": typecheck_filtering_method,
            "get_or_create": typecheck_filtering_method,
            "aget_or_create": typecheck_filtering_method,
            "update_or_create": typecheck_filtering_method,
            "aupdate_or_create": typecheck_filtering_method,
            "exclude": typecheck_filtering_method,
            "prefetch_related": partial(
                querysets.extract_prefetch_related_annotations, django_context=self.django_context
            ),
            "select_related": partial(querysets.validate_select_related, django_context=self.django_context),
            "bulk_update": partial(
                querysets.validate_bulk_update, django_context=self.django_context, method="bulk_update"
            ),
            "abulk_update": partial(
                querysets.validate_bulk_update, django_context=self.django_context, method="abulk_update"
            ),
            "bulk_create": partial(
                querysets.validate_bulk_create, django_context=self.django_context, method="bulk_create"
            ),
            "abulk_create": partial(
                querysets.validate_bulk_create, django_context=self.django_context, method="abulk_create"
            ),
            "order_by": partial(querysets.validate_order_by, django_context=self.django_context),
            "earliest": partial(querysets.validate_order_by, django_context=self.django_context),
            "aearliest": partial(querysets.validate_order_by, django_context=self.django_context),
            "latest": partial(querysets.validate_order_by, django_context=self.django_context),
            "alatest": partial(querysets.validate_order_by, django_context=self.django_context),
            "defer": partial(querysets.validate_defer_only, django_context=self.django_context, is_defer=True),
            "only": partial(querysets.validate_defer_only, django_context=self.django_context, is_defer=False),
            "distinct": partial(querysets.validate_distinct, django_context=self.django_context),
            "update": partial(querysets.validate_update, django_context=self.django_context),
            "aupdate": partial(querysets.validate_update, django_context=self.django_context),
            "in_bulk": partial(querysets.validate_in_bulk, django_context=self.django_context),
            "ain_bulk": partial(querysets.validate_in_bulk, django_context=self.django_context),
        }

    @override
    def get_method_hook(self, fullname: str) -> Callable[[MethodContext], MypyType] | None:
        class_fullname, _, method_name = fullname.rpartition(".")
        # Methods called very often -- short circuit for minor speed up
        if method_name == "__init_subclass__" or fullname.startswith("builtins."):
            return None

        if method_name == "__get__":
            return refine_related_manager if class_fullname in _RELATED_MANAGER_DESCRIPTORS else None

        info = self._get_typeinfo_or_none(class_fullname)
        if not info:
            return None

        if class_fullname.endswith("QueryDict") and info.has_base(fullnames.QUERYDICT_CLASS_FULLNAME):
            return check_querydict_is_mutable

        if method_name in self.manager_and_queryset_method_hooks and helpers.has_any_of_bases(
            info, [fullnames.QUERYSET_CLASS_FULLNAME, fullnames.MANAGER_CLASS_FULLNAME]
        ):
            return self.manager_and_queryset_method_hooks[method_name]

        if method_name in ("save", "asave") and helpers.is_model_type(info):
            return partial(save.validate_save_update_fields, django_context=self.django_context, method=method_name)

        if method_name == "get_field" and info.has_base(fullnames.OPTIONS_CLASS_FULLNAME):
            return partial(meta.return_proper_field_type_from_get_field, django_context=self.django_context)

        if (
            method_name == "get_model"
            and info.has_base(fullnames.APPS_FULLNAME)
            # `StateApps` returns historical models rebuilt from migration state whose fields
            # differ from the current definitions, so narrowing to the current model is wrong.
            and not info.has_base(fullnames.STATE_APPS_FULLNAME)
        ):
            return partial(apps.resolve_model_for_get_model, django_context=self.django_context)

        if helpers.has_any_of_bases(info, [fullnames.QUERYSET_CLASS_FULLNAME, fullnames.MANAGER_CLASS_FULLNAME]):
            return partial(querysets.merge_annotations_from_custom_method, django_context=self.django_context)

        return None

    @override
    def get_customize_class_mro_hook(self, fullname: str) -> Callable[[ClassDefContext], None] | None:
        info = self._get_typeinfo_or_none(fullname)
        if not info:
            return None

        if info.has_base(fullnames.BASE_MANAGER_CLASS_FULLNAME):
            return partial(reparametrize_generic_class, base_class_fullname=fullnames.BASE_MANAGER_CLASS_FULLNAME)

        if info.has_base(fullnames.QUERYSET_CLASS_FULLNAME):
            return partial(
                reparametrize_generic_class,
                base_class_fullname=fullnames.QUERYSET_CLASS_FULLNAME,
                bind_explicit_args=True,
            )

        if info.has_base(fullnames.FIELD_FULLNAME):
            return partial(reparametrize_generic_class, base_class_fullname=fullnames.FIELD_FULLNAME)

        return None

    @override
    def get_metaclass_hook(self, fullname: str) -> Callable[[ClassDefContext], None] | None:
        if fullname == fullnames.MODEL_METACLASS_FULLNAME:
            return partial(MetaclassAdjustments.adjust_model_class, plugin_config=self.plugin_config)
        return None

    @override
    def get_base_class_hook(self, fullname: str) -> Callable[[ClassDefContext], None] | None:
        info = self._get_typeinfo_or_none(fullname)
        if not info:
            return None

        # Base class is a Model class definition
        if helpers.is_model_type(info):
            return partial(process_model_class, django_context=self.django_context)

        # Base class is a Form class definition
        if info.has_base(fullnames.BASEFORM_CLASS_FULLNAME):
            return forms.make_meta_nested_class_inherit_from_any

        # Base class is a QuerySet class definition
        if info.has_base(fullnames.QUERYSET_CLASS_FULLNAME):
            return add_as_manager_to_queryset_class
        return None

    @override
    def get_attribute_hook(self, fullname: str) -> Callable[[AttributeContext], MypyType] | None:
        class_name, _, attr_name = fullname.rpartition(".")

        # Lookup of a settings variable
        if class_name == fullnames.DUMMY_SETTINGS_BASE_CLASS:
            return partial(
                settings.get_type_of_settings_attribute,
                django_context=self.django_context,
                plugin_config=self.plugin_config,
            )

        info = self._get_typeinfo_or_none(class_name)
        if not info:
            return None

        # Lookup of a method on a dynamically generated manager class
        # i.e. a manager class only existing while mypy is running, not collected from the AST
        if info.has_base(
            fullnames.BASE_MANAGER_CLASS_FULLNAME
        ) and "from_queryset_manager" in helpers.get_django_metadata(info):
            return resolve_manager_method

        if (
            info.has_base(fullnames.CHOICES_TYPE_METACLASS_FULLNAME)
            and attr_name in {"choices", "labels", "values", "__empty__"}
        ) or (info.has_base(fullnames.CHOICES_CLASS_FULLNAME) and attr_name in {"label", "value"}):
            return choices.transform_into_proper_attr_type

        return None

    @override
    def get_type_analyze_hook(self, fullname: str) -> Callable[[AnalyzeTypeContext], MypyType] | None:
        if fullname in fullnames.ANNOTATED_TYPES_FULLNAMES:
            return partial(handle_annotated_type, fullname=fullname)
        if fullname == "django.contrib.auth.models._User":
            return partial(get_user_model, django_context=self.django_context)
        return None

    @override
    def get_dynamic_class_hook(self, fullname: str) -> Callable[[DynamicClassDefContext], None] | None:
        # Create a new manager class definition when a manager's '.from_queryset' classmethod is called
        class_name, _, method_name = fullname.rpartition(".")
        if method_name == "from_queryset":
            info = self._get_typeinfo_or_none(class_name)
            if info and info.has_base(fullnames.BASE_MANAGER_CLASS_FULLNAME):
                return create_new_manager_class_from_from_queryset_method
        return None

    @cached_property
    def _report_config_data(self) -> dict[str, Any]:
        # Cache would be cleared if any settings do change.
        extra_data = {
            # The additional deps depend on the installed apps
            "INSTALLED_APPS": list(self.django_context.settings.INSTALLED_APPS),
            # The user model determines the `_User` alias expansion
            "AUTH_USER_MODEL": self.django_context.settings.AUTH_USER_MODEL,
            # The implicit `pk` field type depends on `DEFAULT_AUTO_FIELD`
            "DEFAULT_AUTO_FIELD": self.django_context.settings.DEFAULT_AUTO_FIELD,
            "django_version": _package_version("django"),
            "django_stubs_version": _package_version("django-stubs"),
        }
        if (django_stubs_ext_version := _package_version("django-stubs-ext")) is not None:
            extra_data["django_stubs_ext_version"] = django_stubs_ext_version
        return self.plugin_config.to_json(extra_data)

    @cached_property
    def _model_relations_by_module(self) -> dict[str, list[list[str]]]:
        """Each model module's relations as [model, field name, related model], sorted so the cache key is stable."""
        return {
            module: sorted(
                [model_name, field_name, helpers.get_class_fullname(related_model_cls)]
                for model_name, model_class in model_classes.items()
                for field_name, related_model_cls in self._iter_related_models(model_class)
            )
            for module, model_classes in self.django_context.model_modules.items()
        }

    @override
    def report_config_data(self, ctx: ReportConfigContext) -> dict[str, Any]:
        model_relations = self._model_relations_by_module.get(ctx.id)
        # TODO: remove once https://github.com/python/mypy/issues/20279 is resolved
        # dmypy started from a fine-grained cache crashes when this rejects only some modules' cache
        if model_relations is None or self.options.cache_fine_grained:
            return self._report_config_data
        # A relation declared in another module changes this module's attributes and deps without changing its source
        return {**self._report_config_data, "model_relations": model_relations}


@cache
def _package_version(package: str) -> str | None:
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return None


def plugin(version: str) -> type[NewSemanalDjangoPlugin]:
    return NewSemanalDjangoPlugin
