from __future__ import annotations

from typing import Any, assert_type

from django.db import models

from django_stubs_ext.db.models.manager import ManyRelatedManager, RelatedManager


class Author(models.Model):
    pass


class Book(models.Model):
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    editor = models.ForeignKey(Author, on_delete=models.SET_NULL, null=True, related_name="edited_books")


class Review(models.Model):
    reviewer = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="+")


class Letter(models.Model):
    author = models.ForeignKey("test_related_reverse.Author", on_delete=models.CASCADE)


class Category(models.Model):
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True)


class Profile(models.Model):
    author = models.OneToOneField(Author, on_delete=models.CASCADE)


class Anthology(models.Model):
    authors = models.ManyToManyField(Author)


def foreign_key_adds_an_id_attribute(book: Book) -> None:
    # pyrefly misses `<fk>_id` with django-stubs: https://github.com/pyrefly-org/pyrefly/issues/5900
    assert_type(book.author_id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    assert_type(book.editor_id, int | None)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]


def reverse_accessor_is_a_related_manager() -> None:
    # TODO: missing Django support in pyright and ty.
    # See https://github.com/typeddjango/django-stubs/issues/579 and https://github.com/astral-sh/ty/issues/1018.
    assert_type(Author().book_set, RelatedManager[Book])  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Author().edited_books, RelatedManager[Book])  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Author().letter_set, RelatedManager[Letter])  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Category().category_set, RelatedManager[Category])  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]


def plus_related_name_hides_the_reverse_accessor() -> None:
    Author().review_set  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]


def one_to_one_reverse_accessor_is_the_related_instance() -> None:
    # TODO: missing Django support in pyright and ty.
    # See https://github.com/typeddjango/django-stubs/issues/579 and https://github.com/astral-sh/ty/issues/1018.
    assert_type(Author().profile, Profile)  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    Author().profile_set  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]


# The auto-created through model can't be named, hence `Any`.
def many_to_many_reverse_accessor_is_a_many_related_manager() -> ManyRelatedManager[Anthology, Any]:
    # TODO: missing Django support in pyright and ty.
    # See https://github.com/typeddjango/django-stubs/issues/579 and https://github.com/astral-sh/ty/issues/1018.
    assert_type(Author().anthology_set.all(), models.QuerySet[Anthology])  # pyright: ignore[reportAttributeAccessIssue, reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    return Author().anthology_set  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType, reportUnknownVariableType]  # ty: ignore[missing-attribute]
