from __future__ import annotations

from collections import defaultdict
from functools import reduce
from operator import or_
from typing import TYPE_CHECKING, NamedTuple, Self, TypedDict, cast

from mypy import checker
from mypy.checker import TypeChecker
from mypy.checkmember import analyze_member_access
from mypy.expandtype import expand_type
from mypy.lookup import lookup_fully_qualified
from mypy.maptype import map_instance_to_supertype
from mypy.mro import calculate_mro
from mypy.nodes import (
    GDEF,
    MDEF,
    ArgKind,
    AssignmentStmt,
    Block,
    CallExpr,
    ClassDef,
    Context,
    Expression,
    MemberExpr,
    MypyFile,
    NameExpr,
    Node,
    RefExpr,
    StrExpr,
    SymbolTable,
    SymbolTableNode,
    TypeInfo,
    Var,
)
from mypy.plugin import (
    AttributeContext,
    CheckerPluginInterface,
    ClassDefContext,
    DynamicClassDefContext,
    FunctionContext,
    MethodContext,
)
from mypy.semanal import SemanticAnalyzer
from mypy.semanal_shared import has_placeholder, parse_bool
from mypy.typeanal import fix_instance, make_optional_type
from mypy.typeops import try_getting_str_literals_from_type
from mypy.types import (
    AnyType,
    CallableType,
    ExtraAttrs,
    Instance,
    LiteralType,
    NoneTyp,
    ProperType,
    TupleType,
    Type,
    TypedDictType,
    TypeOfAny,
    TypeVarType,
    UnionType,
    get_proper_type,
)
from mypy.types import Type as MypyType
from mypy.typevars import fill_typevars, fill_typevars_with_any

from mypy_django_plugin.lib import fullnames

if TYPE_CHECKING:
    from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence

    from django.db.models.base import Model

    from mypy_django_plugin.django.context import DjangoContext


class DjangoTypeMetadata(TypedDict, total=False):
    is_abstract_model: bool
    is_annotated_model: bool
    from_queryset_manager: str
    reverse_managers: dict[str, str]
    m2m_throughs: dict[str, str]
    m2m_managers: dict[str, str]
    manager_to_model: str


def get_django_metadata(model_info: TypeInfo) -> DjangoTypeMetadata:
    return cast("DjangoTypeMetadata", model_info.metadata.setdefault("django", {}))


def get_reverse_manager_info(
    api: TypeChecker | SemanticAnalyzer, model_info: TypeInfo, derived_from: str
) -> TypeInfo | None:
    manager_fullname = get_django_metadata(model_info).get("reverse_managers", {}).get(derived_from)
    if not manager_fullname:
        return None

    return lookup_fully_qualified_typeinfo(api, manager_fullname)


def set_reverse_manager_info(model_info: TypeInfo, derived_from: str, fullname: str) -> None:
    get_django_metadata(model_info).setdefault("reverse_managers", {})[derived_from] = fullname


def get_many_to_many_manager_info(
    api: TypeChecker | SemanticAnalyzer, *, to: TypeInfo, derived_from: str
) -> TypeInfo | None:
    manager_fullname = get_django_metadata(to).get("m2m_managers", {}).get(derived_from)
    if not manager_fullname:
        return None

    return lookup_fully_qualified_typeinfo(api, manager_fullname)


def set_many_to_many_manager_info(to: TypeInfo, derived_from: str, manager_info: TypeInfo) -> None:
    get_django_metadata(to).setdefault("m2m_managers", {})[derived_from] = manager_info.fullname


def mark_as_annotated_model(model: TypeInfo) -> None:
    get_django_metadata(model)["is_annotated_model"] = True


def is_annotated_model(model: TypeInfo) -> bool:
    return get_django_metadata(model).get("is_annotated_model", False)


def get_or_create_annotated_type(api: SemanticAnalyzer, model_info: TypeInfo, annotations_info: TypeInfo) -> TypeInfo:
    """Look up or create the `Model@AnnotatedWith` synthetic class for *model_info*."""
    annotated_model_name = model_info.name + "@AnnotatedWith"
    annotated_model = lookup_fully_qualified_typeinfo(api, model_info.fullname + "@AnnotatedWith")
    if annotated_model is None:
        model_type = model_instance(model_info)
        annotations_type = fill_typevars(annotations_info)
        assert isinstance(annotations_type, Instance)
        model_module = api.modules[model_info.module_name]
        annotated_model = add_new_class_for_module(
            model_module, name=annotated_model_name, bases=[model_type, annotations_type]
        )
        annotated_model.defn.type_vars = annotations_info.defn.type_vars
        annotated_model.add_type_vars()
        mark_as_annotated_model(annotated_model)
    return annotated_model


class IncompleteDefnException(Exception):
    pass


def lookup_fully_qualified_typeinfo(api: TypeChecker | SemanticAnalyzer, fullname: str) -> TypeInfo | None:
    sym = lookup_fully_qualified(fullname, api.modules)
    node = sym.node if sym is not None else None
    if not isinstance(node, TypeInfo):
        return None
    return node


def lookup_class_typeinfo(api: TypeChecker, klass: type | None) -> TypeInfo | None:
    if klass is None:
        return None

    fullname = get_class_fullname(klass)
    return lookup_fully_qualified_typeinfo(api, fullname)


def get_class_fullname(klass: type) -> str:
    return klass.__module__ + "." + klass.__qualname__


def get_min_argument_count(ctx: MethodContext | FunctionContext) -> int:
    """
    Return the number of non-star arguments passed to the function.
    Excludes *args and **kwargs since their count is indeterminate.
    """
    return sum(not kind.is_star() for kinds in ctx.arg_kinds for kind in kinds)


class DjangoModel(NamedTuple):
    """A small wrapper around a django model runtime object and associated mypy type info"""

    # The Django model at runtime
    cls: type[Model]
    # The associated Mypy Instance
    typ: Instance
    # Is an annotated variant of a model ie `MyModel@AnnotatedWith`. See `AddAnnotateUtilities`
    is_annotated: bool

    @property
    def info(self) -> TypeInfo:
        return self.typ.type

    @property
    def annotations(self) -> Mapping[str, MypyType]:
        """Attributes added by `.annotate()`, `Prefetch(to_attr=...)` or `WithAnnotations`"""
        return self.typ.extra_attrs.attrs if self.typ.extra_attrs else {}

    @classmethod
    def from_model_type(cls, model_type: Instance, django_context: DjangoContext) -> Self | None:
        model_info = model_type.type
        is_annotated = is_annotated_model(model_info)

        model_cls = (
            django_context.get_model_class_by_fullname(model_info.bases[0].type.fullname)
            if is_annotated
            else django_context.get_model_class_by_fullname(model_info.fullname)
        )
        if model_cls is None:
            return None

        return cls(cls=model_cls, typ=model_type, is_annotated=is_annotated)


def extract_model_type_from_queryset(queryset_type: Instance) -> Instance | None:
    """Extract the django model `Instance` associated to a queryset `Instance`"""
    for base_type in [queryset_type, *queryset_type.type.bases]:
        if (
            # Queryset/Manager subclasses providing the model type as a type param
            # Ex:
            #     class MyQuerySet(models.QuerySet[MyModel]):
            #         ...
            not len(base_type.args)
            # Manager generated by `ProcessManyToManyFields.create_many_related_manager`
            # type param is the Through model, not the model associated with the queryset.
            # We need to skip in that case to get it from the parent `ManyRelatedManager` Instance.
            or base_type.type.has_base(fullnames.MANY_RELATED_MANAGER)
        ):
            continue
        model = get_proper_type(base_type.args[0])
        if isinstance(model, Instance) and is_model_type(model.type):
            return model
    return None


def get_model_info_from_qs_ctx(
    ctx: MethodContext,
    django_context: DjangoContext,
) -> DjangoModel | None:
    """
    Extract DjangoModel details from a queryset/manager `MethodContext`
    """
    if not (isinstance(ctx.type, Instance) and (model_type := extract_model_type_from_queryset(ctx.type))):
        return None

    # In `QuerySet[Article, WithAnnotations[Article, TD]]` only the row knows the annotations, use it as the model
    row = get_proper_type(ctx.type.args[1]) if len(ctx.type.args) > 1 else None
    if (
        isinstance(row, Instance)
        and is_annotated_model(row.type)
        and row.type.bases[0].type.fullname == model_type.type.fullname
    ):
        model_type = row

    return DjangoModel.from_model_type(model_type, django_context)


def _get_class_init_type(call: CallExpr) -> CallableType | None:
    callee_node: Node | None = call.callee

    if isinstance(callee_node, RefExpr):
        callee_node = callee_node.node

    if (
        isinstance(callee_node, TypeInfo)
        and (init_sym := callee_node.get("__init__"))
        and isinstance((init_type := get_proper_type(init_sym.type)), CallableType)
    ):
        return init_type
    return None


def get_class_init_argument_by_name(call: CallExpr, name: str) -> Expression | None:
    """Adaptation of `mypy.plugins.common._get_argument` for class initializers"""
    callee_type = _get_class_init_type(call)
    if not callee_type:
        return None

    argument = callee_type.argument_by_name(name)
    if not argument:
        return None
    assert argument.name

    for i, (attr_name, attr_value) in enumerate(
        zip(call.arg_names, call.args, strict=False),
        start=1,  # Start at one to skip first `self` arg
    ):
        if argument.pos is not None and not attr_name and i == argument.pos:
            return attr_value
        if attr_name == argument.name:
            return attr_value

    return None


def get_call_argument_by_name(ctx: FunctionContext | MethodContext, name: str) -> Expression | None:
    """
    Return the expression for the specific argument.
    This helper supports named and positional arguments and should only be used with non-star arguments.

    Ex:
        Given `def my_func(a: int, b: str), `get_call_argument_by_name(ctx, "b")` works for`
        - `my_func(1, b="x")`
        - `my_func(1, "x")`
    """
    # try and pull the named argument from the caller first
    for kinds, argnames, args in zip(ctx.arg_kinds, ctx.arg_names, ctx.args, strict=False):
        for kind, argname, arg in zip(kinds, argnames, args, strict=False):
            if kind == ArgKind.ARG_NAMED and argname == name:
                return arg

    if name not in ctx.callee_arg_names:
        return None

    idx = ctx.callee_arg_names.index(name)
    args = ctx.args[idx]
    if len(args) != 1:
        # Either an error or no value passed.
        return None
    return args[0]


def get_bool_call_argument_by_name(ctx: FunctionContext | MethodContext, name: str, *, default: bool) -> bool:
    """
    Return the boolean value for an argument or the default if it's not found.
    """
    arg_value = get_call_argument_by_name(ctx, name)
    if arg_value is not None:
        parsed_value = parse_bool(arg_value)
        if parsed_value is not None:
            return parsed_value
    return default


def get_call_argument_type_by_name(ctx: FunctionContext | MethodContext, name: str) -> MypyType | None:
    """Return the type for the specific argument.

    This helper should only be used with non-star arguments.
    """
    if name not in ctx.callee_arg_names:
        return None
    idx = ctx.callee_arg_names.index(name)
    arg_types = ctx.arg_types[idx]
    if len(arg_types) != 1:
        # Either an error or no value passed.
        return None
    return arg_types[0]


def is_optional(typ: MypyType) -> bool:
    typ = get_proper_type(typ)
    return isinstance(typ, UnionType) and any(isinstance(get_proper_type(item), NoneTyp) for item in typ.items)


def get_literal_str_type(typ: Type) -> str | None:
    """Extract the str value of a string like type if possible"""
    values = try_getting_str_literals_from_type(typ)
    return values[0] if values is not None and len(values) == 1 else None


def has_any_of_bases(info: TypeInfo, bases: Iterable[str]) -> bool:
    return any(info.has_base(base_fullname) for base_fullname in bases)


def has_placeholder_type_vars(info: TypeInfo) -> bool:
    return any(has_placeholder(type_var) for type_var in info.defn.type_vars)


def iter_bases(info: TypeInfo) -> Iterator[Instance]:
    for base in info.bases:
        yield base
        yield from iter_bases(base.type)


def gather_keyword_arguments(ctx: FunctionContext | MethodContext) -> TypedDictType:
    """
    Gather the types of the provided keyword arguments into a `TypedDictType`. Regular named arguments and unpacked
    `Required` `TypedDict` entries are collected normally, but unpacked `NotRequired` `TypedDict` entries are collected
    into a union of the types for any overlapping keyword names.
    """
    api = get_typechecker_api(ctx)
    kwargs: dict[str, MypyType] = {}
    named = (ArgKind.ARG_NAMED, ArgKind.ARG_NAMED_OPT)
    typed_dicts = set()
    merged_optional: dict[str, list[MypyType]] = defaultdict(list)

    for slot in zip(ctx.arg_kinds, ctx.arg_types, ctx.arg_names, strict=False):
        for kind, arg_type, name in zip(*slot, strict=False):
            arg_type = get_proper_type(arg_type)
            if kind in named:
                assert name is not None
                kwargs[name] = arg_type
            elif kind == ArgKind.ARG_STAR2 and isinstance(arg_type, TypedDictType) and arg_type not in typed_dicts:
                typed_dicts.add(arg_type)
                for name, item_type in arg_type.items.items():
                    item_type = get_proper_type(item_type)
                    if name in arg_type.required_keys:
                        # Mypy should be checking that TypedDicts do not overlap, so leave any error reporting to it
                        if name not in kwargs:
                            kwargs[name] = item_type
                    else:
                        merged_optional[name].append(item_type)

    optional_keys = merged_optional.keys() - kwargs.keys()
    return make_typeddict(
        api,
        # add a union with all optional TypedDict items
        kwargs | {k: UnionType.make_union(merged_optional[k]) for k in optional_keys},
        required_keys=kwargs.keys(),
    )


def get_private_descriptor_type(type_info: TypeInfo, private_field_name: str, is_nullable: bool) -> MypyType:
    """Return declared type of type_info's private_field_name (used for private Field attributes)"""
    sym = type_info.get(private_field_name)
    if sym is None:
        return AnyType(TypeOfAny.explicit)

    node = sym.node
    if isinstance(node, Var):
        descriptor_type = node.type
        if descriptor_type is None:
            return AnyType(TypeOfAny.explicit)

        if is_nullable:
            descriptor_type = make_optional_type(descriptor_type)
        return descriptor_type
    return AnyType(TypeOfAny.explicit)


def get_field_type_from_model_type_info(info: TypeInfo | None, field_name: str) -> Instance | None:
    if info is None:
        return None
    field_node = info.get(field_name)
    if field_node is None:
        return None
    field_type = get_proper_type(field_node.type)
    if not isinstance(field_type, Instance):
        return None
    # Field declares a set and a get type arg. Fallback to `None` when we can't find any args.
    # Not every model attribute is a field,
    # a reverse o2o accessor is a two arg descriptor whose args would be misread as set/get types.
    if len(field_type.args) != 2 or not field_type.type.has_base(fullnames.FIELD_FULLNAME):
        return None
    return field_type


class FieldTypeArgs(NamedTuple):
    set: ProperType
    get: ProperType


def fill_field_defaults(field_info: TypeInfo, api: TypeChecker | SemanticAnalyzer) -> Instance:
    """Build an Instance of `field_info` with its PEP 696 defaults applied."""
    inst = Instance(field_info, ())
    fix_instance(inst, api.fail, api.note, disallow_any=False, options=api.options, use_generic_error=True)
    return inst


def get_field_type_args(field_type: Instance) -> FieldTypeArgs | None:
    """Extract (_ST_contra, _GT_co) from a Field instance by mapping to the base Field class."""
    base_field_info = next((base for base in field_type.type.mro if base.fullname == fullnames.FIELD_FULLNAME), None)
    if base_field_info is None:
        return None
    mapped = map_instance_to_supertype(field_type, base_field_info)
    return FieldTypeArgs(set=get_proper_type(mapped.args[0]), get=get_proper_type(mapped.args[1]))


def get_nested_meta_node_for_current_class(info: TypeInfo) -> TypeInfo | None:
    metaclass_sym = info.names.get("Meta")
    if metaclass_sym is not None and isinstance(metaclass_sym.node, TypeInfo):
        return metaclass_sym.node
    return None


def create_type_info(name: str, module: str, bases: list[Instance]) -> TypeInfo:
    # make new class expression
    classdef = ClassDef(name, Block([]))
    classdef.fullname = module + "." + name

    # make new TypeInfo
    new_typeinfo = TypeInfo(SymbolTable(), classdef, module)
    new_typeinfo.bases = bases
    calculate_mro(new_typeinfo)
    new_typeinfo.metaclass_type = new_typeinfo.calculate_metaclass_type()

    classdef.info = new_typeinfo

    return new_typeinfo


def add_new_class_for_module(
    module: MypyFile,
    name: str,
    bases: list[Instance],
    fields: dict[str, MypyType] | None = None,
    no_serialize: bool = False,
) -> TypeInfo:
    new_class_unique_name = checker.gen_unique_name(name, module.names)

    new_typeinfo = create_type_info(new_class_unique_name, module.fullname, bases)

    # add fields
    if fields:
        for field_name, field_type in fields.items():
            var = Var(field_name, type=field_type)
            var.info = new_typeinfo
            var._fullname = new_typeinfo.fullname + "." + field_name
            new_typeinfo.names[field_name] = SymbolTableNode(
                MDEF, var, plugin_generated=True, no_serialize=no_serialize
            )

    module.names[new_class_unique_name] = SymbolTableNode(
        GDEF, new_typeinfo, plugin_generated=True, no_serialize=no_serialize
    )
    return new_typeinfo


def build_reparametrized_subclass(
    module: MypyFile, base_info: TypeInfo, name: str, *, unique_name: bool, line: int = -1
) -> TypeInfo:
    """
    Create a `TypeInfo` subclassing generic `base_info`, generic over the same type vars.
    """
    base_instance = fill_typevars(base_info)
    assert isinstance(base_instance, Instance)
    if unique_name:
        info = add_new_class_for_module(module, name, bases=[base_instance])
    else:
        info = create_type_info(name, module.fullname, bases=[base_instance])
    info.defn.type_vars = base_info.defn.type_vars.copy()
    info.add_type_vars()
    info.set_line(line)
    info.defn.set_line(line)
    return info


def make_oneoff_named_tuple(
    api: TypeChecker, name: str, fields: dict[str, MypyType], extra_bases: list[Instance] | None = None
) -> TupleType:
    if extra_bases is None:
        extra_bases = []
    namedtuple_info = add_new_class_for_module(
        api.tree, name, bases=[api.named_generic_type("typing.NamedTuple", []), *extra_bases], fields=fields
    )
    return TupleType(list(fields.values()), fallback=Instance(namedtuple_info, []))


def extend_oneoff_named_tuple(
    api: TypeChecker, name: str, original: TupleType, extra_fields: Mapping[str, MypyType]
) -> TupleType:
    existing_fields = {
        field_name: sym.node.type or AnyType(TypeOfAny.special_form)
        for field_name, sym in original.partial_fallback.type.names.items()
        if sym.plugin_generated and isinstance(sym.node, Var)
    }
    return make_oneoff_named_tuple(api, name, {**existing_fields, **extra_fields})


def make_tuple(api: TypeChecker, fields: list[MypyType]) -> TupleType:
    # fallback for tuples is any builtins.tuple instance
    fallback = api.named_generic_type("builtins.tuple", [AnyType(TypeOfAny.special_form)])
    return TupleType(fields, fallback=fallback)


def convert_any_to_type(typ: MypyType, referred_to_type: MypyType) -> MypyType:
    proper_type = get_proper_type(typ)
    if isinstance(proper_type, UnionType):
        converted_items = []
        for item in proper_type.items:
            converted_items.append(convert_any_to_type(item, referred_to_type))
        return UnionType.make_union(converted_items, line=typ.line, column=typ.column)
    if isinstance(proper_type, AnyType):
        return referred_to_type

    return typ


def reparametrize_field_type(field_type: Instance, set_type: MypyType, get_type: MypyType) -> Instance:
    """Replace `Any` placeholders in the set/get type args of a Field Instance, preserving any additional args."""
    new_set_type = convert_any_to_type(field_type.args[0], set_type)
    new_get_type = convert_any_to_type(field_type.args[1], get_type)
    return field_type.copy_modified(args=[new_set_type, new_get_type, *field_type.args[2:]])


def _get_fallback_typeddict(api: SemanticAnalyzer | CheckerPluginInterface) -> Instance:
    if isinstance(api, CheckerPluginInterface):
        return api.named_generic_type("typing._TypedDict", [])
    return api.named_type("typing._TypedDict", [])


def make_typeddict(
    api: SemanticAnalyzer | CheckerPluginInterface,
    fields: dict[str, MypyType],
    *,
    required_keys: Collection[str] | None = None,
    readonly_keys: Collection[str] | None = None,
) -> TypedDictType:
    """Create a TypedDictType from a python dict of field names and types."""
    return TypedDictType(
        items=fields,
        required_keys=set(fields.keys() if required_keys is None else required_keys),
        readonly_keys=set(readonly_keys or ()),
        fallback=_get_fallback_typeddict(api),
    )


def filter_typeddict(
    api: SemanticAnalyzer | CheckerPluginInterface,
    func: Callable[[str, MypyType], bool],
    *values: TypedDictType | dict[str, MypyType],
) -> TypedDictType:
    """
    Applies a filter function to one or more TypeDictTypes, merging them if more than one is provided, and returns a
    TypedDictType with only the entries for which the function returns `True`.
    """
    value = merge_typeddict(api, *values)
    filtered = {k: v for k, v in value.items.items() if func(k, v)}
    return make_typeddict(
        api,
        filtered,
        required_keys=value.required_keys & filtered.keys(),
        readonly_keys=value.readonly_keys & filtered.keys(),
    )


def map_typeddict(
    api: SemanticAnalyzer | CheckerPluginInterface,
    func: Callable[[MypyType], MypyType],
    *values: TypedDictType | dict[str, MypyType],
) -> TypedDictType:
    """
    Applies a mapping function to one or more TypedDictTypes, merging them if more than one is provided, and returns a
    TypedDictType with new values as returned by the mapping function.
    """
    value = merge_typeddict(api, *values)
    return TypedDictType(
        items={k: func(v) for k, v in value.items.items()},
        required_keys=value.required_keys,
        readonly_keys=value.readonly_keys,
        fallback=_get_fallback_typeddict(api),
    )


def merge_typeddict(
    api: SemanticAnalyzer | CheckerPluginInterface, *values: TypedDictType | dict[str, MypyType]
) -> TypedDictType:
    """Merge TypedDictType types into one with anonymous fallback."""
    normalized = [v if isinstance(v, TypedDictType) else make_typeddict(api, v) for v in values]

    return TypedDictType(
        items=reduce(or_, (v.items for v in normalized)),
        required_keys=reduce(or_, (v.required_keys for v in normalized)),
        readonly_keys=reduce(or_, (v.readonly_keys for v in normalized)),
        fallback=_get_fallback_typeddict(api),
    )


def resolve_string_attribute_value(attr_expr: Expression, django_context: DjangoContext) -> str | None:
    if isinstance(attr_expr, StrExpr):
        return attr_expr.value

    if isinstance(attr_expr, NameExpr) and isinstance(attr_expr.node, Var) and attr_expr.node.type is not None:
        return get_literal_str_type(attr_expr.node.type)

    # support extracting from settings, in general case it's unresolvable yet
    if isinstance(attr_expr, MemberExpr):
        member_name = attr_expr.name
        if (
            isinstance(attr_expr.expr, NameExpr)
            and attr_expr.expr.fullname == "django.conf.settings"
            and hasattr(django_context.settings, member_name)
        ):
            return getattr(django_context.settings, member_name)  # type: ignore[no-any-return]
    return None


def get_semanal_api(ctx: ClassDefContext | DynamicClassDefContext) -> SemanticAnalyzer:
    if not isinstance(ctx.api, SemanticAnalyzer):
        raise TypeError("Not a SemanticAnalyzer")
    return ctx.api


def get_typechecker_api(ctx: AttributeContext | MethodContext | FunctionContext) -> TypeChecker:
    if not isinstance(ctx.api, TypeChecker):
        raise TypeError("Not a TypeChecker")
    return ctx.api


def check_types_compatible(
    ctx: FunctionContext | MethodContext, *, expected_type: MypyType, actual_type: MypyType, error_message: str
) -> None:
    api = get_typechecker_api(ctx)
    api.check_subtype(actual_type, expected_type, ctx.context, error_message, "got", "expected")


def add_new_sym_for_info(
    info: TypeInfo, name: str, sym_type: MypyType, *, no_serialize: bool = False, is_classvar: bool = False
) -> None:
    # type=: type of the variable itself
    var = Var(name=name, type=sym_type)
    # var.info: type of the object variable is bound to
    var.info = info
    var._fullname = info.fullname + "." + name
    var.is_initialized_in_class = True
    var.is_inferred = True
    var.is_classvar = is_classvar
    info.names[name] = SymbolTableNode(MDEF, var, plugin_generated=True, no_serialize=no_serialize)


def is_abstract_model(model: TypeInfo) -> bool:
    if model.fullname in fullnames.DJANGO_ABSTRACT_MODELS:
        return True

    if not is_model_type(model):
        return False

    metadata = get_django_metadata(model)
    if metadata.get("is_abstract_model") is not None:
        return metadata["is_abstract_model"]

    meta = model.names.get("Meta")
    # Check if 'abstract' is declared in this model's 'class Meta' as
    # 'abstract = True' won't be inherited from a parent model.
    if meta is not None and isinstance(meta.node, TypeInfo) and "abstract" in meta.node.names:
        for stmt in meta.node.defn.defs.body:
            if (
                # abstract =
                isinstance(stmt, AssignmentStmt)
                and len(stmt.lvalues) == 1
                and isinstance(stmt.lvalues[0], NameExpr)
                and stmt.lvalues[0].name == "abstract"
            ):
                # abstract = True (builtins.bool)
                rhs_is_true = parse_bool(stmt.rvalue) is True
                # abstract: Literal[True]
                stmt_type = get_proper_type(stmt.type)
                is_literal_true = isinstance(stmt_type, LiteralType) and stmt_type.value is True
                metadata["is_abstract_model"] = rhs_is_true or is_literal_true
                return metadata["is_abstract_model"]

    metadata["is_abstract_model"] = False
    return False


def resolve_lazy_reference(
    reference: str, *, api: TypeChecker | SemanticAnalyzer, django_context: DjangoContext, ctx: Context
) -> TypeInfo | None:
    """
    Attempts to resolve a lazy reference(e.g. "<app_label>.<object_name>") to a 'TypeInfo' instance.
    """
    if "." not in reference:
        # <object_name> -- needs prefix of <app_label>. We can't implicitly solve
        # what app label this should be, yet.
        return None

    # Reference conforms to the structure of a lazy reference: '<app_label>.<object_name>'
    fullname = django_context.model_class_fullname_for_label(reference)
    if fullname is not None:
        model_info = lookup_fully_qualified_typeinfo(api, fullname)
        if model_info is not None:
            return model_info
        if isinstance(api, SemanticAnalyzer) and not api.final_iteration:
            # Getting this far, where Django matched the reference but we still can't
            # find it, we want to defer
            api.defer()
    else:
        api.fail("Could not match lazy reference with any model", ctx)
    return None


def is_model_type(info: TypeInfo) -> bool:
    return info.metaclass_type is not None and info.metaclass_type.type.has_base(fullnames.MODEL_METACLASS_FULLNAME)


def get_model_instance(typ: MypyType) -> Instance | None:
    """Return `typ` when it is a model, or its upper bound when it is a type var bounded by a model."""
    typ = get_proper_type(typ)
    if isinstance(typ, TypeVarType):
        typ = get_proper_type(typ.upper_bound)
    return typ if isinstance(typ, Instance) and is_model_type(typ.type) else None


def model_instance(model_info: TypeInfo) -> Instance:
    """Instance of a model class, with `Any` for the type vars of a generic model."""
    instance = fill_typevars_with_any(model_info)
    assert isinstance(instance, Instance)
    return instance


def get_app_label_of_model(model_info: TypeInfo, django_context: DjangoContext) -> str | None:
    """Return the app label of a model, or None if no installed app contains it."""
    model_cls = django_context.get_model_class_by_fullname(model_info.fullname)
    if model_cls is not None:
        return model_cls._meta.app_label
    # An abstract model has no runtime class here, Django labels it after the app that contains its module
    app_config = django_context.apps_registry.get_containing_app_config(model_info.module_name)
    return app_config.label if app_config is not None else None


def get_model_from_expression(
    expr: Expression,
    *,
    self_model: TypeInfo,
    api: TypeChecker | SemanticAnalyzer,
    django_context: DjangoContext,
) -> Instance | None:
    """
    Attempts to resolve an expression to a 'TypeInfo' instance. Any lazy reference
    argument(e.g. "<app_label>.<object_name>") to a Django model is also attempted.
    """
    if isinstance(expr, RefExpr) and isinstance(expr.node, TypeInfo) and is_model_type(expr.node):
        return model_instance(expr.node)

    if isinstance(expr, StrExpr) and expr.value == "self":
        return model_instance(self_model)

    lazy_reference = None
    if isinstance(expr, StrExpr):
        lazy_reference = expr.value
        if "." not in lazy_reference:
            model_cls = django_context.get_model_class_by_bare_name(
                lazy_reference, app_label=get_app_label_of_model(self_model, django_context)
            )
            if model_cls is None:
                # An abstract model can name a model that only the app of a concrete subclass has
                return None
            lazy_reference = model_cls._meta.label
    elif (
        isinstance(expr, MemberExpr)
        and isinstance(expr.expr, NameExpr)
        and f"{expr.expr.fullname}.{expr.name}" == fullnames.AUTH_USER_MODEL_FULLNAME
    ):
        lazy_reference = django_context.settings.AUTH_USER_MODEL

    if lazy_reference is not None:
        model_info = resolve_lazy_reference(lazy_reference, api=api, django_context=django_context, ctx=expr)
        if model_info is not None:
            return model_instance(model_info)
    return None


def fill_instance(typ: TypeInfo, args: Sequence[MypyType]) -> Instance:
    """
    `Instance(typ, args)` with the trailing type vars filled from their PEP 696 defaults,
    e.g. `fill_instance(Manager, [MyModel])` is `Manager[MyModel, QuerySet[MyModel, MyModel]]`.
    A raw `Instance` doesn't apply defaults, and a non-generic class gets no args at all.
    """
    type_vars = typ.defn.type_vars
    filled = list(args[: len(type_vars)])
    env = {type_var.id: arg for type_var, arg in zip(type_vars, filled, strict=False)}
    for type_var in type_vars[len(filled) :]:
        if not type_var.has_default():
            filled.append(AnyType(TypeOfAny.from_omitted_generics))
        elif has_placeholder(type_var.default):
            raise IncompleteDefnException(f"Type var default of {typ.fullname!r} is not analyzed yet")
        else:
            filled.append(expand_type(type_var.default, env))
        env[type_var.id] = filled[-1]
    return Instance(typ, filled)


def merge_extra_attrs(
    base_extra_attrs: ExtraAttrs | None,
    *,
    new_attrs: dict[str, MypyType] | None = None,
    new_immutable: set[str] | None = None,
    drop_prefix: str | None = None,
) -> ExtraAttrs:
    """
    Create a new `ExtraAttrs` by merging new attributes/immutable fields into a base.

    If base_extra_attrs is None, creates a fresh ExtraAttrs with only the new values.
    `drop_prefix`, if given, removes existing attrs whose key starts with it before merging in new_attrs.
    """
    if base_extra_attrs:
        attrs = base_extra_attrs.attrs
        if drop_prefix is not None:
            attrs = {k: v for k, v in attrs.items() if not k.startswith(drop_prefix)}
        return ExtraAttrs(
            attrs={**attrs, **new_attrs} if new_attrs is not None else attrs.copy(),
            immutable=(
                base_extra_attrs.immutable | new_immutable
                if new_immutable is not None
                else base_extra_attrs.immutable.copy()
            ),
            mod_name=None,
        )
    return ExtraAttrs(
        attrs=new_attrs or {},
        immutable=new_immutable,
        mod_name=None,
    )


def _resolve_field_descriptor_type(
    api: TypeChecker, info: TypeInfo | None, field_name: str, context: Context, *, is_lvalue: bool
) -> ProperType:
    if info is None:
        return AnyType(TypeOfAny.from_error)
    instance = model_instance(info)
    return get_proper_type(
        analyze_member_access(
            name=field_name,
            typ=instance,
            context=context,
            is_lvalue=is_lvalue,
            is_super=False,
            is_operator=False,
            original_type=instance,
            chk=api,
            suppress_errors=True,
        )
    )


def get_field_set_type(api: TypeChecker, context: Context, info: TypeInfo | None, field_name: str) -> ProperType:
    """Resolve `<model>.<field_name> = ...` rvalue type via Field's `__set__` overloads.

    For `name = CharField()` -> `str | int | Combinable`.
    For `name = CharField(null=True)` -> `str | int | Combinable | None`.
    """
    return _resolve_field_descriptor_type(api, info, field_name, context, is_lvalue=True)


def get_field_get_type(api: TypeChecker, context: Context, info: TypeInfo | None, field_name: str) -> ProperType:
    """Resolve `<model_instance>.<field_name>` read type via Field's `__get__` overloads.

    For `name = CharField()` -> `str`.
    For `name = CharField(null=True)` -> `str | None`.
    """
    return _resolve_field_descriptor_type(api, info, field_name, context, is_lvalue=False)
