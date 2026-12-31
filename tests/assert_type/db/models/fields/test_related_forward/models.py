from __future__ import annotations

import sys
from typing import Any, assert_type

from django.db import models


class Author(models.Model):
    pass


class Book(models.Model):
    author = models.ForeignKey(Author, on_delete=models.CASCADE, swappable=False)
    editor = models.ForeignKey(Author, on_delete=models.SET_NULL, null=True)
    sequel = models.ForeignKey("self", on_delete=models.SET_NULL, null=True)
    reviewer = models.ForeignKey(to=Author, on_delete=models.SET_NULL, null=True)


class Profile(models.Model):
    user = models.OneToOneField(Author, on_delete=models.CASCADE, swappable=False)
    mentor = models.OneToOneField(Author, on_delete=models.SET_NULL, null=True)
    best_book = models.OneToOneField("test_related_forward.Book", on_delete=models.CASCADE)
    sponsor = models.OneToOneField(to=Author, on_delete=models.SET_NULL, null=True)


# `DB_CASCADE`/`DB_SET_NULL` are only available in Django 6.1+ but we test against Django 5.2.x on Python < 3.12.
if sys.version_info >= (3, 12):

    class Review(models.Model):
        book = models.ForeignKey(Book, on_delete=models.DB_CASCADE)
        author = models.OneToOneField(Author, on_delete=models.DB_SET_NULL)


def test_related() -> None:
    assert_type(Book().author, Author)
    assert_type(Profile().user, Author)


def class_reference_with_null_true_is_optional() -> None:
    assert_type(Book().editor, Author | None)
    assert_type(Profile().mentor, Author | None)
    Book().editor = None
    Book().author = None  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # ty: ignore[invalid-assignment]  # pyrefly: ignore[bad-assignment]


def to_keyword_reads_like_positional() -> None:
    assert_type(Book().reviewer, Author | None)
    assert_type(Profile().sponsor, Author | None)


def lazy_reference_is_only_resolved_by_django_aware_checkers() -> None:
    # TODO: missing Django support in pyright and ty, a lazy reference reads `Any` there.
    # See https://github.com/typeddjango/django-stubs/issues/579 and https://github.com/astral-sh/ty/issues/1018.
    assert_type(Book().sequel, Book | None)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(Profile().best_book, Book)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]


def non_literal_null_is_deprecated(flag: bool) -> None:
    models.ForeignKey(Author, on_delete=models.CASCADE, null=flag)  # type: ignore[deprecated]  # pyright: ignore[reportDeprecated]  # pyrefly: ignore[deprecated]  # ty: ignore[deprecated]
    models.OneToOneField(Author, on_delete=models.CASCADE, null=flag)  # type: ignore[deprecated]  # pyright: ignore[reportDeprecated]  # pyrefly: ignore[deprecated]  # ty: ignore[deprecated]


def single_type_arg_is_also_the_get_type(fk: models.ForeignKey[Author], book: Book) -> None:
    assert_type(fk.__get__(book, Book), Author)


class Annotated(models.Model):
    # pyrefly and ty accept the mismatch, ty on purpose: https://github.com/astral-sh/ty/issues/4977
    author: models.ForeignKey[Author] = models.ForeignKey(Author, on_delete=models.SET_NULL, null=True)  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]
    profile: models.OneToOneField[Author] = models.OneToOneField(Author, on_delete=models.SET_NULL, null=True)  # type: ignore[assignment]  # pyright: ignore[reportAssignmentType]
    editor: models.ForeignKey[Author | None] = models.ForeignKey(Author, on_delete=models.SET_NULL, null=True)
    author_with_any_set_type: models.ForeignKey[Any, Author] = models.ForeignKey(Author, on_delete=models.CASCADE)
    profile_with_any_set_type: models.OneToOneField[Any, Author] = models.OneToOneField(
        Author, on_delete=models.CASCADE
    )


def annotation_matching_the_call_is_kept() -> None:
    assert_type(Annotated().editor, Author | None)


def any_set_type_keeps_get_type() -> None:
    assert_type(Annotated().author_with_any_set_type, Author)
    assert_type(Annotated().profile_with_any_set_type, Author)


class Reader(models.Model):
    reading_list = models.ManyToManyField("Book", related_name="readers")  # pyright: ignore[reportUnknownVariableType]


def test_m2m_field(reader: Reader, book: Book) -> None:
    assert_type(reader.reading_list.all(), models.QuerySet[Book])  # ty: ignore[type-assertion-failure]  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]
    assert_type(book.readers.all(), models.QuerySet[Reader])  # ty: ignore[type-assertion-failure, missing-attribute]  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure, reportAttributeAccessIssue]
