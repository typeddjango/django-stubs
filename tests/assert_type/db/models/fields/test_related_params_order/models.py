from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import QuerySet

from django_stubs_ext.db.models.manager import RelatedManager


class Publisher(models.Model):
    pass


class Book(models.Model):
    publisher = models.ForeignKey(on_delete=models.CASCADE, to=Publisher, related_name="books")
    publisher2 = models.ForeignKey(to=Publisher, related_name="books2", on_delete=models.CASCADE)


def foreign_key_field_different_order_of_params() -> None:
    book = Book()
    assert_type(book.publisher, Publisher)
    assert_type(book.publisher2, Publisher)

    publisher = Publisher()
    assert_type(publisher.books, RelatedManager[Book, QuerySet[Book, Book]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(publisher.books2, RelatedManager[Book, QuerySet[Book, Book]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
