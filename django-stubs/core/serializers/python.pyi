from collections.abc import Iterable, Mapping
from typing import Any, NotRequired, TypedDict, type_check_only

from django.core.serializers import base
from django.db.models.base import Model

@type_check_only
class _PythonSerializedObject(TypedDict):
    model: str
    pk: NotRequired[Any]
    fields: dict[str, Any]

class Serializer(base.Serializer):
    objects: list[_PythonSerializedObject]
    def get_dump_object(self, obj: Model) -> _PythonSerializedObject: ...

class Deserializer(base.Deserializer):
    def __init__(
        self,
        object_list: Iterable[Mapping[str, Any]],
        *,
        using: str = ...,
        ignorenonexistent: bool = False,
        **options: Any,
    ) -> None: ...
