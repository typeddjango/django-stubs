from __future__ import annotations

from django.db import models
from typing_extensions import TypeVar

_M = TypeVar("_M", bound=models.Model)


class VisibleQuerySet(models.QuerySet[_M]): ...


# `from_queryset` managers are plugin-only
VisibleManager = models.Manager.from_queryset(VisibleQuerySet)  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
