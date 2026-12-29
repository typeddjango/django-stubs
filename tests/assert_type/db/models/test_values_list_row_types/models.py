from __future__ import annotations

from typing import TypedDict, assert_type

from django.db import models
from django.db.models.query import QuerySet


class TransactionQuerySet(models.QuerySet["Transaction"]):
    pass


class Transaction(models.Model):
    total = models.IntegerField()


def subclass_of_queryset_has_proper_typings_on_methods() -> None:
    class Row(TypedDict):
        id: int
        total: int

    assert_type(TransactionQuerySet(), TransactionQuerySet[Transaction, Transaction])  # pyright: ignore[reportInvalidTypeArguments]
    assert_type(TransactionQuerySet().values(), QuerySet[Transaction, Row])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(TransactionQuerySet().values_list(), QuerySet[Transaction, tuple[int, int]])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class Author(models.Model):
    pass


class Book(models.Model):
    authors = models.ManyToManyField(Author, related_name="books")


def values_list_of_many_to_many_field() -> None:
    assert_type(Book.objects.values_list("authors"), QuerySet[Book, tuple[int]])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Author.objects.values_list("books"), QuerySet[Author, tuple[int]])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class Blog(models.Model):
    num_posts = models.IntegerField()
    text = models.CharField(max_length=100, blank=True)


def queryset_values_list_blank_charfield() -> None:
    values = Blog.objects.values_list("text").get()
    assert_type(values, tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class B(models.Model):
    name = models.CharField()


class A(models.Model):
    b = models.ForeignKey(B, on_delete=models.CASCADE)
    name = models.IntegerField()


def handles_field_with_same_name_on_other_model() -> None:
    assert_type(A.objects.values_list("name", "b__name").get(), tuple[int, str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
