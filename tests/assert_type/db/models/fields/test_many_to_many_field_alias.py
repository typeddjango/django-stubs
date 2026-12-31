from __future__ import annotations

from typing import TypeAlias

from django.db import models
from typing_extensions import TypeVar

T = TypeVar("T", bound=models.Model)
ManyToManyFieldAlias: TypeAlias = models.ManyToManyField[T, T]
