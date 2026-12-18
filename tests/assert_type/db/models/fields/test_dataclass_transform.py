from __future__ import annotations

from typing import Any, assert_type, dataclass_transform

from django.db import models


@dataclass_transform()
class Schema: ...


class Payload(Schema):
    # A bare `CharField` would make `__init__` and writes take the model value, not a field.
    field: models.CharField[Any, Any]


def build_get_and_set_field_typed_attribute() -> None:
    payload = Payload(field=models.CharField(max_length=10))
    assert_type(payload.field, models.CharField[Any, Any])
    payload.field = models.CharField()
