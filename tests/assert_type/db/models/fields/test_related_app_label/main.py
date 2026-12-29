from __future__ import annotations

from typing import assert_type

from tests.assert_type.db.models.fields.test_related.models import Publisher
from tests.assert_type.db.models.fields.test_related_app_label.models import Book


def to_parameter_as_string_with_application_name__model_imported() -> None:
    book = Book()
    assert_type(book.publisher, Publisher)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
