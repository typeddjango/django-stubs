from __future__ import annotations

from typing import Self, assert_type

from django.db import models


class B(models.Model): ...


class QS(models.QuerySet["A"]): ...


Manager = models.Manager.from_queryset(QS)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


class A(models.Model):
    field = models.CharField()
    b = models.ForeignKey(B, on_delete=models.CASCADE)
    objects = Manager()  # pyright: ignore[reportUnknownVariableType]


def test_reverse_manager_with_foreign_key() -> None:
    assert_type(B().a_set.filter(field="something"), QS[A, A])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportInvalidTypeArguments, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[missing-attribute, type-assertion-failure]


class MyQuerySet(models.QuerySet):  # pyright: ignore[reportMissingTypeArgument]
    pass


MyManager = models.Manager.from_queryset(MyQuerySet)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


class MyModel(models.Model):
    objects = MyManager()  # pyright: ignore[reportUnknownVariableType]

    @classmethod
    def recent(cls) -> MyQuerySet[Self]:  # pyright: ignore[reportInvalidTypeArguments]  # ty: ignore[invalid-type-form]
        return cls.objects.filter(pk__gt=0)  # pyright: ignore[reportReturnType, reportUnknownMemberType, reportUnknownVariableType]  # pyrefly: ignore[bad-return]


class SubModel(MyModel):
    pass


def from_queryset_manager_is_self_typed_on_the_model_class() -> None:
    assert_type(SubModel.recent(), MyQuerySet[SubModel, SubModel])  # pyright: ignore[reportInvalidTypeArguments]  # ty: ignore[type-assertion-failure]
    assert_type(MyModel.recent().get(), MyModel)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
