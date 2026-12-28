from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models.query import QuerySet


class Publisher(models.Model):
    pass


class Blog(models.Model):
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)


def values_list_flat_true_with_ids() -> None:
    assert_type(Blog.objects.values_list("id", flat=True), QuerySet[Blog, int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Blog.objects.values_list("publisher", flat=True), QuerySet[Blog, int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Blog.objects.values_list("publisher_id", flat=True), QuerySet[Blog, int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    # is Iterable[int]
    assert_type(list(Blog.objects.values_list("id", flat=True)), list[int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
