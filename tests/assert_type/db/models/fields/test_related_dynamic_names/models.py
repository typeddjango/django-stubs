from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import QuerySet

from django_stubs_ext.db.models.manager import RelatedManager


class User(models.Model):
    pass


def get_user_model_name() -> str:
    return "test_related_dynamic_names.User"


class Profile(models.Model):
    user = models.ForeignKey(to=get_user_model_name(), on_delete=models.CASCADE)


def related_field_to_extracted_from_function() -> None:
    assert_type(Profile().user, User)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class Publisher(models.Model):
    pass


class Entry(models.Model):
    publisher = models.ForeignKey(to=Publisher, related_name="%(class)ss", on_delete=models.CASCADE)

    class Meta:
        abstract = True


class Book(Entry):
    pass


class Article(Entry):
    pass


def related_manager_name_defined_by_pattern() -> None:
    assert_type(Publisher().books, RelatedManager[Book, QuerySet[Book, Book]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(Publisher().articles, RelatedManager[Article, QuerySet[Article, Article]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
