from __future__ import annotations

from typing import assert_type

from django.db import models
from typing_extensions import override


class MyQuerySet(models.QuerySet):  # pyright: ignore[reportMissingTypeArgument]
    pass


class MyManager(models.Manager["MyModel", MyQuerySet["MyModel"]]):  # pyright: ignore[reportInvalidTypeArguments]  # ty: ignore[invalid-type-form]
    @override
    def get_queryset(self) -> MyQuerySet[MyModel]:  # pyright: ignore[reportInvalidTypeArguments, reportUndefinedVariable]  # ty: ignore[invalid-type-form]
        return MyQuerySet(self.model, using=self._db)


class MyModel(models.Model):
    objects_my_manager = MyManager()
    objects_from_queryset = models.Manager.from_queryset(MyQuerySet)()  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


# Regression test for https://github.com/typeddjango/django-stubs/issues/2602
def custom_manager_and_from_queryset_for_untyped_custom_queryset() -> None:
    assert_type(MyModel.objects_my_manager.all(), MyQuerySet[MyModel, MyModel])  # pyright: ignore[reportInvalidTypeArguments]  # ty: ignore[type-assertion-failure]
    assert_type(MyModel.objects_my_manager.get(), MyModel)
    assert_type(MyModel.objects_my_manager.all().get(), MyModel)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(MyModel.objects_from_queryset.all(), MyQuerySet[MyModel, MyModel])  # pyright: ignore[reportAssertTypeFailure, reportInvalidTypeArguments, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(MyModel.objects_from_queryset.get(), MyModel)  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(MyModel.objects_from_queryset.all().get(), MyModel)  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
