from __future__ import annotations

from typing import assert_type

from .book import Book as Book
from .publisher import Publisher as Publisher


def if_model_is_defined_as_name_of_the_class_look_for_it_in_the_same_app() -> None:
    assert_type(Book().publisher, Publisher)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
