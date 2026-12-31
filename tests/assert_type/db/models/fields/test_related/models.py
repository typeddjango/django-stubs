from __future__ import annotations

from typing import assert_type

from django.db import models


class Publisher(models.Model):
    pass


class Book(models.Model):
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)
    owner = models.ForeignKey(db_column="model_id", to="auth.User", on_delete=models.CASCADE)


def foreign_key_field_creates_attribute_with_underscore_id() -> None:
    book = Book()
    assert_type(book.publisher_id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    assert_type(book.owner_id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[type-assertion-failure]
