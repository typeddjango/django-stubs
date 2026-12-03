from __future__ import annotations

from typing import assert_type

from django.db import models

from ..related_abstract_outside_app import Label, OutsideBase
from .abstract import Base


class Author(models.Model):
    pass


class Book(models.Model):
    authors = models.ManyToManyField("Author", through="BookAuthor")  # pyright: ignore[reportUnknownVariableType]
    reviewers = models.ManyToManyField(to="Author", related_name="+")  # pyright: ignore[reportUnknownVariableType]


class BookAuthor(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)


class Publisher(models.Model):
    pass


class Magazine(Base):
    pass


class Sticker(OutsideBase):
    pass


def bare_model_name_is_resolved_in_the_app_of_the_model() -> None:
    assert_type(Book().authors.get(), Author)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(Book().reviewers.get(), Author)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(Book.authors.through, type[BookAuthor])  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Book.authors.through.objects.get().author, Author)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def bare_model_name_on_an_abstract_model_is_resolved_in_its_app() -> None:
    assert_type(Magazine().publisher, Publisher)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Magazine().owner, Publisher)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Magazine().publishers.get(), Publisher)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def bare_model_name_on_an_abstract_model_outside_any_app_is_resolved_in_its_module() -> None:
    assert_type(Sticker().label, Label)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(Sticker().main_label, Label)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(Sticker().labels.get(), Label)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
