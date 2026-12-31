from __future__ import annotations

from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=200)
    published = models.DateField()
    pages = models.IntegerField()


# Only the mypy plugin checks the keywords, the stubs take `**kwargs: Any` as `Model.__init__` does.
def constructor_rejects_a_wrong_field_type() -> None:
    Book(title="The Hitchhiker's Guide to the Galaxy", published=123, pages=180)  # type: ignore[misc]


def constructor_rejects_an_unknown_field() -> None:
    Book(title="The Hitchhiker's Guide to the Galaxy", author="Douglas Adams", pages=180)  # type: ignore[misc]
