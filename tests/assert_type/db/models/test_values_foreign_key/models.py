from __future__ import annotations

from typing import TypedDict, assert_type

from django.db import models


class Publisher(models.Model):
    pass


class Blog(models.Model):
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)


def queryset_foreign_key_object_always_a_primary_key() -> None:
    class Row(TypedDict):
        publisher: int

    class IdRow(TypedDict):
        publisher_id: int

    class AllRow(TypedDict):
        id: int
        publisher_id: int

    values1 = Blog.objects.values("publisher").get()
    assert_type(values1, Row)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values1["publisher"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    values2 = Blog.objects.values("publisher_id").get()
    assert_type(values2, IdRow)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values2["publisher_id"], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    # all values return _id version
    all_values = Blog.objects.values().get()
    assert_type(all_values, AllRow)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
