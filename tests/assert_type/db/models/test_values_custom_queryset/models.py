from __future__ import annotations

from typing import Any, Self, TypedDict, assert_type

from django.db import models
from django.db.models import Value
from django.db.models.query import QuerySet
from typing_extensions import TypeVar

_M = TypeVar("_M", bound=models.Model)
_Row = TypeVar("_Row", default=_M)
_PostRow = TypeVar("_PostRow", default="Post")


class RowQuerySet(models.QuerySet[_M, _Row]):
    def published(self) -> Self:
        return self.all()


class PostQuerySet(models.QuerySet["Post", _PostRow]):
    def published(self) -> Self:
        return self.all()


class ModelOnlyQuerySet(models.QuerySet[_M]): ...


class Blog(models.Model):
    text = models.CharField(max_length=100)
    objects = models.Manager.from_queryset(RowQuerySet)()  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


class Post(models.Model):
    text = models.CharField(max_length=100)
    objects = PostQuerySet.as_manager()


class Tag(models.Model):
    text = models.CharField(max_length=100)
    objects = ModelOnlyQuerySet.as_manager()  # pyright: ignore[reportUnknownVariableType]


class BareQuerySet(models.QuerySet): ...  # pyright: ignore[reportMissingTypeArgument]


class Note(models.Model):
    text = models.CharField(max_length=100)
    objects = BareQuerySet.as_manager()  # pyright: ignore[reportUnknownVariableType]


def queryset_values_keeps_custom_queryset_with_row_type_var() -> None:
    class TextRow(TypedDict):
        text: str

    class FooRow(TypedDict):
        foo: Any

    assert_type(Blog.objects.values("text"), RowQuerySet[Blog, TextRow])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Blog.objects.filter(id=1).values("text").published().first(), TextRow | None)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Blog.objects.values_list("text", flat=True).published().first(), str | None)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Blog.objects.values("text").values_list("id", "text"), RowQuerySet[Blog, tuple[int, str]])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Post.objects.values("text").published(), PostQuerySet[TextRow])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Post.objects.annotate(foo=Value("bar")).values("foo"), PostQuerySet[FooRow])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    # The plugin makes an unparametrized subclass generic over both type vars
    assert_type(Note.objects.values("text"), BareQuerySet[Note, TextRow])  # pyright: ignore[reportAssertTypeFailure, reportInvalidTypeArguments, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    # Without its own row type var, the queryset falls back to a plain QuerySet
    assert_type(Tag.objects.values("text"), QuerySet[Tag, TextRow])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
