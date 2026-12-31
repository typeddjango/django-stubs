from __future__ import annotations

from typing import TypedDict, assert_type

from django.db import models


class Publisher(models.Model):
    pass


class Blog(models.Model):
    name = models.CharField(max_length=100)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)


def select_all_related_model_values_for_every_current_value() -> None:
    class Row(TypedDict):
        id: int
        blog__name: str

    related_model_values = Publisher.objects.values("id", "blog__name").get()
    assert_type(related_model_values, Row)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
