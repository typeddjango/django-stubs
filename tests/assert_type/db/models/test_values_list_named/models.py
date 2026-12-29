from __future__ import annotations

from typing import assert_type

from django.db import models


class Publisher(models.Model):
    name = models.CharField(max_length=100)


class Blog(models.Model):
    num_articles = models.IntegerField()
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)


class Entry(models.Model):
    text = models.CharField(max_length=100)
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE)


def named_true_with_related_model_fields() -> None:
    values = Entry.objects.values_list("blog__num_articles", "blog__publisher__name", named=True).get()
    assert_type(values.blog__num_articles, int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values.blog__publisher__name, str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    pk_values = Entry.objects.values_list("blog__pk", "blog__publisher__pk", named=True).get()
    assert_type(pk_values.blog__pk, int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(pk_values.blog__publisher__pk, int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    # reverse relation
    reverse_values = Blog.objects.values_list("entry__text", named=True).get()
    assert_type(reverse_values.entry__text, str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
