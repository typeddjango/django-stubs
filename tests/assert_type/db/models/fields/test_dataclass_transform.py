from __future__ import annotations

from typing import TYPE_CHECKING, dataclass_transform

if TYPE_CHECKING:
    from django.db import models


@dataclass_transform()
class Schema: ...


class Payload(Schema):
    field: models.CharField
