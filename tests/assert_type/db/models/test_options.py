# Custom fields must resolve under `disallow_any_generics` too, which the rest of `tests/assert_type` turns off.
# mypy: disallow-any-generics

from __future__ import annotations

from typing import Any, Generic, assert_type

from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.contrib.postgres.fields import IntegerRangeField
from django.core.files.base import File
from django.db import models
from django.db.models.fields.reverse_related import ForeignObjectRel
from typing_extensions import TypeVar

_T = TypeVar("_T")
_U = TypeVar("_U")
_V = TypeVar("_V")


class CustomFileField(models.FileField):
    pass


class BoundField(models.CharField[str, str]):
    pass


class SingleArgField(models.Field[_T, _T]):
    pass


class ThreeArgField(models.Field[_T, _U], Generic[_T, _U, _V]):
    pass


def get_fields_rejects_append() -> None:
    fields = User._meta.get_fields()
    fields.append(User._meta.get_field("username"))  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]


# Only the mypy plugin resolves a field from its name.
# https://github.com/typeddjango/django-stubs/issues/3938
def get_field_on_function_local_model() -> None:
    class Resource(models.Model):
        pk = models.CompositePrimaryKey("builtin", "bound")
        builtin = models.FileField()
        custom = CustomFileField()
        bound = BoundField()
        single = SingleArgField[int]()
        three = ThreeArgField[int, str, bytes]()
        int_range = IntegerRangeField()
        relations = GenericRelation(ContentType)
        content_object = GenericForeignKey()
        not_a_field: int = 1

    assert_type(Resource._meta.get_field("pk"), models.CompositePrimaryKey)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("builtin"), models.FileField[str | File[bytes] | File[str], str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("custom"), CustomFileField)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("bound"), BoundField)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("single"), SingleArgField[int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("three"), ThreeArgField[int, str, bytes])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("int_range"), IntegerRangeField)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("relations"), GenericRelation[ContentType])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("content_object"), GenericForeignKey)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Resource._meta.get_field("not_a_field"), models.Field[Any, Any] | ForeignObjectRel)


def get_field_inherited_from_generic_model() -> None:
    class Base(models.Model, Generic[_T]):
        two_args = models.Field[_T, _T]()
        single = SingleArgField[_T]()

        class Meta:
            abstract = True

    class Child(Base[int]):
        pass

    assert_type(Child._meta.get_field("two_args"), models.Field[int, int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Child._meta.get_field("single"), SingleArgField[int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
