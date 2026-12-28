from __future__ import annotations

from typing import TypedDict, assert_type

from django.db import models


class Publisher(models.Model):
    pass


class Blog(models.Model):
    num_posts = models.IntegerField()
    text = models.CharField(max_length=100)


def queryset_values_method_returns_typeddict() -> None:
    class Row(TypedDict):
        num_posts: int
        text: str

    class PkRow(TypedDict):
        pk: int

    values = Blog.objects.values("num_posts", "text").get()
    assert_type(values, Row)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values["num_posts"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values["text"], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    values_pk = Blog.objects.values("pk").get()
    assert_type(values_pk, PkRow)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_pk["pk"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def queryset_values_all_values() -> None:
    class Row(TypedDict):
        id: int
        num_posts: int
        text: str

    all_values_dict = Blog.objects.values().get()
    assert_type(all_values_dict, Row)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(all_values_dict["id"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(all_values_dict["num_posts"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(all_values_dict["text"], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
