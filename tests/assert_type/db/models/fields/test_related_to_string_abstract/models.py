from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from django.db.models.query import QuerySet


class Publisher(models.Model):
    name = models.CharField()


class MyModel(models.Model):
    pass


class PrintedGood(MyModel):
    publisher = models.ForeignKey(to="test_related_to_string_abstract.Publisher", on_delete=models.CASCADE)

    class Meta:
        abstract = True

    @property
    def siblings(self) -> QuerySet[PrintedGood]:
        return self.__class__.objects.filter(publisher=self.publisher)


class Book(PrintedGood):
    name = models.CharField()
