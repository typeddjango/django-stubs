from __future__ import annotations

from typing import TYPE_CHECKING, Any

from typing_extensions import dataclass_transform

if TYPE_CHECKING:
    from django.db import models


@dataclass_transform(kw_only_default=True)
class Schema:
    def __init__(self, **kwargs: Any) -> None: ...


class Payload(Schema):
    name: models.CharField
    count: models.IntegerField[int, int]


def field_typed_attributes_take_their_set_type_in_a_dataclass_transform_init() -> None:
    Payload(name="a", count=1)
