from __future__ import annotations

import itertools
import os
import sys
from collections import defaultdict
from contextlib import contextmanager
from functools import cached_property
from typing import TYPE_CHECKING, Literal

from django.core.exceptions import FieldDoesNotExist, FieldError
from django.db import models
from django.db.models.base import Model
from django.db.models.constants import LOOKUP_SEP
from django.db.models.fields import Field
from django.db.models.fields.related import ForeignKey, RelatedField
from django.db.models.fields.reverse_related import ForeignObjectRel
from django.db.models.lookups import Exact, In
from django.db.models.sql.query import Query
from mypy.typeanal import make_optional_type
from mypy.types import AnyType, Instance, ProperType, TypeOfAny, UnionType, get_proper_type
from mypy.types import Type as MypyType

from mypy_django_plugin.exceptions import UnregisteredModelError
from mypy_django_plugin.lib import fullnames, helpers

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable, Iterator, Mapping, Sequence

    from django.apps.registry import Apps
    from django.conf import LazySettings
    from django.db.models.expressions import Expression
    from django.db.models.options import _AnyField
    from mypy.checker import TypeChecker
    from mypy.nodes import Context
    from mypy.plugin import MethodContext


@contextmanager
def temp_environ() -> Generator[None]:
    """Allow the ability to set os.environ temporarily"""
    environ = dict(os.environ)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(environ)


def initialize_django(settings_module: str) -> tuple[Apps, LazySettings]:
    with temp_environ():
        os.environ["DJANGO_SETTINGS_MODULE"] = settings_module

        # add current directory to sys.path
        sys.path.append(os.getcwd())

        from django.apps import apps
        from django.conf import settings

        apps.get_swappable_settings_name.cache_clear()  # type: ignore[attr-defined]
        apps.clear_cache()

        if not settings.configured:
            settings._setup()  # type: ignore[misc]
        apps.populate(settings.INSTALLED_APPS)

    assert apps.apps_ready, "Apps are not ready"
    assert settings.configured, "Settings are not configured"

    return apps, settings


class LookupsAreUnsupported(Exception):
    pass


class DjangoContext:
    def __init__(self, django_settings_module: str) -> None:
        self.django_settings_module = django_settings_module

        apps, settings = initialize_django(self.django_settings_module)
        self.apps_registry = apps
        self.settings = settings

    @cached_property
    def model_modules(self) -> dict[str, dict[str, type[Model]]]:
        """All modules that contain Django models."""
        modules: dict[str, dict[str, type[Model]]] = defaultdict(dict)
        for concrete_model_cls in self.apps_registry.get_models(include_auto_created=True, include_swapped=True):
            modules[concrete_model_cls.__module__][concrete_model_cls.__name__] = concrete_model_cls
            # collect abstract=True models
            for model_cls in concrete_model_cls.mro()[1:]:
                if issubclass(model_cls, Model) and hasattr(model_cls, "_meta") and model_cls._meta.abstract:
                    modules[model_cls.__module__][model_cls.__name__] = model_cls
        return modules

    def get_model_class_by_fullname(self, fullname: str) -> type[Model] | None:
        """Returns None if Model is abstract"""
        module, _, model_cls_name = fullname.rpartition(".")
        return self.model_modules.get(module, {}).get(model_cls_name)

    def get_model_fields(self, model_cls: type[Model]) -> Iterator[Field]:
        for field in model_cls._meta.get_fields():
            if isinstance(field, Field):
                yield field

    def get_model_foreign_keys(self, model_cls: type[Model]) -> Iterator[ForeignKey]:
        for field in model_cls._meta.get_fields():
            if isinstance(field, ForeignKey):
                yield field

    def get_model_related_fields(self, model_cls: type[Model]) -> Iterator[RelatedField]:
        """Get model forward relations"""
        for field in model_cls._meta.get_fields():
            if isinstance(field, RelatedField):
                yield field

    def get_model_relations(self, model_cls: type[Model]) -> Iterator[ForeignObjectRel]:
        """Get model reverse relations"""
        for field in model_cls._meta.get_fields():
            if isinstance(field, ForeignObjectRel):
                yield field

    def iter_related_models(self, model_cls: type[Model]) -> Iterator[tuple[str, type[Model]]]:
        """Yield the field name and related model of each forward and reverse relation of `model_cls`.

        The plugin's `get_additional_deps` and `model_relations_by_module` share it,
        so a new dependency always changes the cache key.
        """
        relations: Iterable[RelatedField | ForeignObjectRel] = itertools.chain(
            # forward relations
            self.get_model_related_fields(model_cls),
            # reverse relations - `related_objects` is private API (according to docstring)
            model_cls._meta.related_objects,
        )
        for field in relations:
            try:
                related_model_cls = self.get_field_related_model_cls(field)
            except UnregisteredModelError:
                continue
            yield field.name, related_model_cls

    @cached_property
    def model_relations_by_module(self) -> dict[str, list[list[str]]]:
        """Each model module's relations as [model, field name, related model], sorted so the cache key is stable."""
        return {
            module: sorted(
                [model_name, field_name, helpers.get_class_fullname(related_model_cls)]
                for model_name, model_cls in model_classes.items()
                for field_name, related_model_cls in self.iter_related_models(model_cls)
            )
            for module, model_classes in self.model_modules.items()
        }

    def get_field_lookup_exact_type(self, api: TypeChecker, field: _AnyField, context: Context) -> MypyType:
        if isinstance(field, RelatedField | ForeignObjectRel):
            related_model_cls = self.get_field_related_model_cls(field)
            rel_model_info = helpers.lookup_class_typeinfo(api, related_model_cls)
            if rel_model_info is None:
                return AnyType(TypeOfAny.explicit)

            primary_key_field = self.get_primary_key_field(related_model_cls)
            primary_key_type = helpers.get_field_get_type(api, context, rel_model_info, primary_key_field.attname)

            model_and_primary_key_type = UnionType.make_union(
                [helpers.model_instance(rel_model_info), primary_key_type]
            )
            return make_optional_type(model_and_primary_key_type)

        field_info = helpers.lookup_class_typeinfo(api, field.__class__)
        if field_info is None:
            return AnyType(TypeOfAny.explicit)
        return helpers.get_private_descriptor_type(field_info, "_pyi_lookup_exact_type", is_nullable=field.null)

    def get_related_target_field(self, related_model_cls: type[Model], field: ForeignKey) -> Field | None:
        # ForeignKey only supports one `to_fields` item (ForeignObject supports many)
        assert len(field.to_fields) == 1
        to_field_name = field.to_fields[0]
        if to_field_name:
            rel_field = related_model_cls._meta.get_field(to_field_name)
            if not isinstance(rel_field, Field):
                return None  # Not supported
        else:
            rel_field = self.get_primary_key_field(related_model_cls)
        if isinstance(rel_field, ForeignKey):
            # A relation stores the value of its own target field, Django's `ForeignKey` delegates to `target_field`
            try:
                return self.get_related_target_field(self.get_field_related_model_cls(rel_field), rel_field)
            except UnregisteredModelError:
                return None
        return rel_field

    def get_primary_key_field(self, model_cls: type[Model]) -> Field:
        for field in model_cls._meta.get_fields():
            if isinstance(field, Field) and field.primary_key:
                return field
        raise ValueError("No primary key defined")

    def get_expected_types(
        self, api: TypeChecker, model_cls: type[Model], context: Context, *, method: str
    ) -> dict[str, MypyType]:
        contenttypes_in_apps = self.apps_registry.is_installed("django.contrib.contenttypes")
        model_info = helpers.lookup_class_typeinfo(api, model_cls)
        is_init = method == "__init__"

        expected_types = {}
        if not model_cls._meta.abstract:
            primary_key_field = self.get_primary_key_field(model_cls)
            pk_set_type = helpers.get_field_set_type(api, context, model_info, primary_key_field.attname)
            # `Model()` may leave the pk unset until save(), auto pks already accept None via their field type
            expected_types["pk"] = make_optional_type(pk_set_type) if is_init else pk_set_type

        for field in model_cls._meta.get_fields():
            if contenttypes_in_apps:
                from django.contrib.contenttypes.fields import GenericForeignKey

                if isinstance(field, GenericForeignKey):
                    # A GenericForeignKey can reference any model, so we can't narrow the assignment type (yet!)
                    expected_types[field.name] = AnyType(TypeOfAny.unannotated)
                    continue

            if isinstance(field, Field):
                field_name = getattr(field, "attname", field.name)
                # Can not determine target_field for recursive relationship when model is abstract
                # We add type ignores here because the plugin might have to check bogus code instantiating
                # recursive abstract model and we need to not crash and gracefully exit.
                if field.related_model == "self" and model_cls._meta.abstract:  # type: ignore[comparison-overlap, unreachable]
                    continue  # type: ignore[unreachable]

                # Accept both `field.attname` and `field.name` when they differ (`fk_name_id` and `fk_name` for a FK)
                names = [field_name, field.name] if field_name != field.name else [field_name]
                for name in names:
                    set_type: MypyType = helpers.get_field_set_type(api, context, model_info, name)
                    if is_init and isinstance(field, ForeignKey):
                        set_type = make_optional_type(set_type)
                    expected_types[name] = set_type

        return expected_types

    @cached_property
    def all_registered_model_classes(self) -> set[type[models.Model]]:
        # Mirror `Apps.get_model()`, which also resolves models that Django creates automatically
        # (e.g. the implicit through model of a many-to-many field) and swapped-in models.
        model_classes = self.apps_registry.get_models(include_auto_created=True, include_swapped=True)

        all_model_bases = set()
        for model_cls in model_classes:
            for base_cls in model_cls.mro():
                if issubclass(base_cls, models.Model):
                    all_model_bases.add(base_cls)

        return all_model_bases

    @cached_property
    def _model_class_fullnames_by_label_lower(self) -> Mapping[str, str]:
        return {
            klass._meta.label_lower: helpers.get_class_fullname(klass)
            for klass in self.all_registered_model_classes
            if klass is not models.Model
        }

    def model_class_fullname_for_label(self, label: str) -> str | None:
        """Model names are case-insensitive, app labels are not (as in `Apps.get_model`)."""
        app_label, _, model_name = label.partition(".")
        return self._model_class_fullnames_by_label_lower.get(f"{app_label}.{model_name.lower()}")

    def get_model_class_by_bare_name(self, name: str, *, app_label: str | None) -> type[Model] | None:
        """
        Resolve a model name without an app label, as Django does for the model that declares the field:
        https://github.com/django/django/blob/6.1.3/django/db/models/fields/related.py#L71-L72
        """
        if app_label is None:
            return None
        try:
            return self.apps_registry.get_model(app_label, name)
        except LookupError:
            return None

    def get_field_related_model_cls(self, field: RelatedField | ForeignObjectRel) -> type[Model]:
        if isinstance(field, RelatedField):
            related_model_cls = field.remote_field.model
        else:
            related_model_cls = field.field.model

        if related_model_cls is None:  # type: ignore[comparison-overlap]
            raise UnregisteredModelError

        if isinstance(related_model_cls, str):
            if related_model_cls == "self":  # type: ignore[unreachable]
                # same model
                related_model_cls = field.model
            elif "." not in related_model_cls:
                # Only an abstract model keeps a bare name: Django resolves it in the app of each concrete subclass
                related_model_cls = self.get_model_class_by_bare_name(
                    related_model_cls, app_label=field.model._meta.app_label
                )
                if related_model_cls is None:
                    raise UnregisteredModelError
            else:
                try:
                    related_model_cls = self.apps_registry.get_model(related_model_cls)
                except LookupError as e:
                    raise UnregisteredModelError from e

        return related_model_cls

    def _resolve_field_from_parts(
        self, field_parts: Iterable[str], model_cls: type[Model]
    ) -> tuple[_AnyField, type[Model]]:
        currently_observed_model = model_cls
        field: _AnyField | None = None
        for field_part in field_parts:
            if field_part == "pk":
                field = self.get_primary_key_field(currently_observed_model)
                continue

            field = currently_observed_model._meta.get_field(field_part)
            if isinstance(field, RelatedField):
                currently_observed_model = self.get_field_related_model_cls(field)
                model_name = currently_observed_model._meta.model_name
                if model_name is not None and field_part == (model_name + "_id"):
                    field = self.get_primary_key_field(currently_observed_model)

            if isinstance(field, ForeignObjectRel):
                currently_observed_model = self.get_field_related_model_cls(field)

        # Guaranteed by `query.solve_lookup_type` before.
        assert isinstance(field, Field | ForeignObjectRel)
        return field, currently_observed_model

    def solve_lookup_type(
        self, model_cls: type[Model], lookup: str
    ) -> tuple[Sequence[str], Sequence[str], Expression | Literal[False]] | None:
        query = Query(model_cls)
        if (lookup == "pk" or lookup.startswith("pk__")) and query.get_meta().pk is None:  # type: ignore[comparison-overlap]
            # Primary key lookup when no primary key field is found, model is presumably
            # abstract and we can't say anything about 'pk'.
            return None
        try:
            return query.solve_lookup_type(lookup)
        # This occurs when the following conditions are met:
        # - model_cls._meta.abstract = True
        # - part of the lookup is a foreign key defined on model_cls where the 'to' argument is a string
        # On abstract models the 'to' parameter is only coalesced into the actual class whenever a subclass of it is
        # instantiated, therefore it is never swapped out for abstract base classes.
        except AttributeError:
            pass
        query_parts = lookup.split(LOOKUP_SEP)
        try:
            field = query.get_meta().get_field(query_parts[0])
        except FieldDoesNotExist:
            return None

        if len(query_parts) == 1:
            return [], [query_parts[0]], False

        if not isinstance(field, RelatedField | ForeignObjectRel):
            return None

        related_model = self.get_field_related_model_cls(field)
        sub_query = Query(related_model).solve_lookup_type(LOOKUP_SEP.join(query_parts[1:]))
        entire_query_parts = [query_parts[0], *sub_query[1]]
        return sub_query[0], entire_query_parts, sub_query[2]

    def resolve_lookup_into_field(self, model_cls: type[Model], lookup: str) -> tuple[_AnyField | None, type[Model]]:
        solved_lookup = self.solve_lookup_type(model_cls, lookup)
        if solved_lookup is None:
            return None, model_cls
        lookup_parts, field_parts, _ = solved_lookup
        if lookup_parts:
            raise LookupsAreUnsupported()
        return self._resolve_field_from_parts(field_parts, model_cls)

    def _resolve_lookup_type_from_lookup_class(
        self, ctx: MethodContext, lookup_cls: type, field: _AnyField | None = None
    ) -> MypyType | None:
        """Resolve the expected type for a lookup class (used both for regular fields and annotated fields)

        Args:
            ctx
            lookup_cls: The Django lookup class (e.g., IsNull, Contains)
            field: Optional field for resolving Field-dependent types (None for annotated fields)

        Returns:
            The resolved type, or None if it couldn't be determined
        """
        api = helpers.get_typechecker_api(ctx)
        lookup_info = helpers.lookup_class_typeinfo(api, lookup_cls)
        if lookup_info is None:
            return None

        for lookup_base in helpers.iter_bases(lookup_info):
            if lookup_base.args and isinstance((lookup_type := get_proper_type(lookup_base.args[0])), Instance):
                # if it's Field, consider lookup_type a __get__ of current field
                if lookup_type.type.fullname == fullnames.FIELD_FULLNAME:
                    if field is None:
                        # No field available (e.g., annotation), can't resolve further
                        return None
                    field_info = helpers.lookup_class_typeinfo(api, field.__class__)
                    if field_info is None:
                        return None
                    field_type_args = helpers.get_field_type_args(helpers.fill_field_defaults(field_info, api))
                    if field_type_args is None:
                        return AnyType(TypeOfAny.explicit)
                    return make_optional_type(field_type_args.get) if field.null else field_type_args.get
                return lookup_type

        return None

    def _resolve_annotated_field_lookup(
        self, ctx: MethodContext, lookup: str, model_instance: Instance
    ) -> MypyType | None:
        """Resolve the expected type for a lookup on an annotated field.

        Args:
            ctx
            lookup: The full lookup string (e.g., 'total__gte' or 'total').
            model_instance: The model instance containing extra_attrs from annotations.

        Returns:
            The resolved mypy type for the lookup, or None if the base field
            is not found in the model's annotations.
        """
        if not helpers.is_annotated_model(model_instance.type) or not model_instance.extra_attrs:
            return None

        lookup_base_field, *annotation_lookup_parts = lookup.split(LOOKUP_SEP)
        annotation_type = model_instance.extra_attrs.attrs.get(lookup_base_field)

        if not annotation_lookup_parts:
            return annotation_type

        lookup_cls = Field().get_lookup(annotation_lookup_parts[-1])

        if lookup_cls is None:
            return annotation_type

        if annotation_type is not None and issubclass(lookup_cls, In):
            return ctx.api.named_generic_type("typing.Iterable", [annotation_type])

        lookup_type = self._resolve_lookup_type_from_lookup_class(ctx, lookup_cls)
        return annotation_type if lookup_type is None else lookup_type

    def resolve_lookup_expected_type(
        self, ctx: MethodContext, model_cls: type[Model], lookup: str, model_instance: Instance
    ) -> MypyType:
        try:
            # solve_lookup_type uses Django's Query.solve_lookup_type(), which raises
            # FieldError for annotated fields since they don't exist on the actual model...
            solved_lookup = self.solve_lookup_type(model_cls, lookup)
        except FieldError as exc:
            # ...so we handle annotation lookups here
            annotation_lookup = self._resolve_annotated_field_lookup(ctx, lookup, model_instance)
            if annotation_lookup is not None:
                return annotation_lookup

            msg = exc.args[0]
            if model_instance.extra_attrs:
                msg = ", ".join((msg, *model_instance.extra_attrs.attrs.keys()))
            ctx.api.fail(msg, ctx.context)
            return AnyType(TypeOfAny.from_error)

        if solved_lookup is None:
            return AnyType(TypeOfAny.implementation_artifact)
        lookup_parts, field_parts, is_expression = solved_lookup
        if is_expression:
            return AnyType(TypeOfAny.explicit)

        field, _ = self._resolve_field_from_parts(field_parts, model_cls)

        lookup_cls = None
        if lookup_parts:
            lookup = lookup_parts[-1]
            lookup_cls = field.get_lookup(lookup)
            if lookup_cls is None:
                # unknown lookup
                return AnyType(TypeOfAny.explicit)

            # The lookup chain may contain intermediate transforms, e.g. 'year' in
            # 'start_date__year__in'. The expected type must be resolved against the
            # transform's output field rather than the original one, otherwise a
            # DateField 'year' transform would incorrectly expect 'date' values
            # instead of 'int'. If any transform in the chain cannot be resolved
            # to a concrete output field, keep the original field as a fallback.
            for transform_name in lookup_parts[:-1]:
                transform_cls = field.get_transform(transform_name) if isinstance(field, Field) else None
                output_field = getattr(transform_cls, "output_field", None)
                if not isinstance(output_field, Field):
                    break
                field = output_field

        if lookup_cls is None or issubclass(lookup_cls, Exact):
            return self.get_field_lookup_exact_type(helpers.get_typechecker_api(ctx), field, ctx.context)

        if issubclass(lookup_cls, In):
            exact_type = self.get_field_lookup_exact_type(helpers.get_typechecker_api(ctx), field, ctx.context)
            return ctx.api.named_generic_type("typing.Iterable", [exact_type])

        resolved_type = self._resolve_lookup_type_from_lookup_class(ctx, lookup_cls, field)
        if resolved_type is not None:
            return resolved_type

        return AnyType(TypeOfAny.explicit)

    def resolve_f_expression_type(self, f_expression_type: Instance) -> ProperType:
        return AnyType(TypeOfAny.explicit)

    @cached_property
    def is_contrib_auth_installed(self) -> bool:
        return "django.contrib.auth" in self.settings.INSTALLED_APPS
