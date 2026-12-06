"""Custom querysets under `disallow_any_generics`, which the rest of `tests/assert_type` turns off."""
# mypy: disallow-any-generics

from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import Value


class ItemQuerySet(models.QuerySet["Item"]):
    def recent(self) -> ItemQuerySet:
        return self.alias(foo=Value(1)).filter(foo=1)


class ArchivedItemQuerySet(ItemQuerySet): ...


class Item(models.Model):
    objects = ItemQuerySet.as_manager()
    archived = ArchivedItemQuerySet.as_manager()


# Regression test from https://github.com/typeddjango/django-stubs/pull/3907
def annotations_are_kept_on_a_queryset_declared_with_its_model() -> None:
    assert_type(Item.objects.all().recent(), ItemQuerySet)
    assert_type(Item.objects.all().alias(foo=Value(1)).filter(foo=1).recent(), ItemQuerySet)
    assert_type(Item.archived.all().alias(foo=Value(1)).filter(foo=1).recent(), ItemQuerySet)
