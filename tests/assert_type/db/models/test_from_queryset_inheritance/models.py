from __future__ import annotations

from typing import ClassVar, Self, assert_type

from django.db.models import Model
from django.db.models.manager import Manager
from django.db.models.query import QuerySet

MyManager = Manager.from_queryset(QuerySet, "MyManager")  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


class Base(Model):
    objects: ClassVar[MyManager[Self]] = MyManager()  # pyright: ignore[reportInvalidTypeForm, reportUnknownVariableType]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[invalid-type-form]


class Sub(Base):
    pass


def from_queryset_model_inheritance() -> None:
    assert_type(Base.objects, MyManager[Base, QuerySet[Base, Base]])  # pyright: ignore[reportInvalidTypeForm, reportUnknownMemberType]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[type-assertion-failure]
    assert_type(Sub.objects, MyManager[Sub, QuerySet[Sub, Sub]])  # pyright: ignore[reportInvalidTypeForm, reportUnknownMemberType]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[type-assertion-failure]
