from __future__ import annotations

from typing import assert_type, dataclass_transform

from django.db import models


@dataclass_transform()
class Schema: ...


class Payload(Schema):
    field: models.CharField


def get_and_set_field_typed_attribute(payload: Payload) -> None:
    assert_type(payload.field, models.CharField[str | int, str])
    payload.field = "value"
    # `Field.__set__` takes the model value whatever the instance, so a field is rejected.
    payload.field = models.CharField()  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # ty: ignore[invalid-assignment]  # pyrefly: ignore[bad-argument-type]
