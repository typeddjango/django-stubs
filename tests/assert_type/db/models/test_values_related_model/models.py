from __future__ import annotations

from typing import TypedDict, assert_type

from django.db import models


class Publisher(models.Model):
    name = models.CharField(max_length=100)


class Blog(models.Model):
    num_articles = models.IntegerField()
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)


class Entry(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE)


def values_with_related_model_fields() -> None:
    class Row(TypedDict):
        blog__num_articles: int
        blog__publisher__name: str

    class PkRow(TypedDict):
        blog__pk: int
        blog__publisher__pk: int

    values = Entry.objects.values("blog__num_articles", "blog__publisher__name").get()
    assert_type(values, Row)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    pk_values = Entry.objects.values("blog__pk", "blog__publisher__pk").get()
    assert_type(pk_values, PkRow)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
