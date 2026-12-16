from __future__ import annotations

import datetime
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import Any, assert_type

from django.db import models
from django.db.models.query import QuerySet, RawQuerySet
from django.utils import timezone


class Blog(models.Model):
    created_at = models.DateTimeField()


def queryset_methods_keep_the_row_type(qs: QuerySet[Blog], manager: models.Manager[Blog]) -> None:
    assert_type(qs.get(id=1), Blog)
    assert_type(iter(qs), Iterator[Blog])
    assert_type(qs.iterator(), Iterator[Blog])
    assert_type(qs.first(), Blog | None)
    assert_type(qs.earliest(), Blog)
    assert_type(qs[0], Blog)
    assert_type(qs[:9], QuerySet[Blog, Blog])
    assert_type(qs[1:9:None], QuerySet[Blog, Blog])
    # a step evaluates the queryset and returns a list
    assert_type(qs[::2], list[Blog])
    assert_type(qs[1:9:2], list[Blog])
    assert_type(qs.create(), Blog)
    assert_type(qs.get_or_create(), tuple[Blog, bool])
    assert_type(qs.exists(), bool)
    assert_type(qs.none(), QuerySet[Blog, Blog])
    assert_type(qs.update_or_create(), tuple[Blog, bool])
    assert_type(qs.explain(), str)
    assert_type(qs.raw(qs.explain()), RawQuerySet[Blog])
    assert_type(qs.raw(qs.explain())[0], Blog)
    assert_type(qs.raw(qs.explain())[:9], list[Blog])
    assert_type(qs.distinct(), QuerySet[Blog, Blog])
    assert_type(qs.distinct("created_at"), QuerySet[Blog, Blog])
    assert_type(qs & qs, QuerySet[Blog, Blog])
    # .dates / .datetimes swap the row type
    assert_type(manager.dates("created_at", "day"), QuerySet[Blog, datetime.date])
    assert_type(manager.datetimes("created_at", "day"), QuerySet[Blog, datetime.datetime])
    # defer / only
    assert_type(qs.defer("created_at"), QuerySet[Blog, Blog])
    assert_type(qs.defer(None), QuerySet[Blog, Blog])
    assert_type(qs.only("created_at"), QuerySet[Blog, Blog])
    qs.only(None)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    # bulk methods
    assert_type(qs.count(), int)
    assert_type(qs.update(created_at=timezone.now()), int)
    assert_type(qs.in_bulk(), dict[Any, Blog])
    assert_type(qs.bulk_update(list(qs), fields=["created_at"]), int)
    assert_type(qs.bulk_create([]), list[Blog])
    assert_type(qs.delete(), tuple[int, dict[str, int]])


async def async_queryset_methods_keep_the_row_type(qs: QuerySet[Blog], manager: models.Manager[Blog]) -> None:
    assert_type(await qs.aget(id=1), Blog)
    assert_type(await qs.afirst(), Blog | None)
    assert_type(await qs.acreate(), Blog)
    assert_type(qs.aiterator(), AsyncIterator[Blog])
    assert_type(manager.aiterator(), AsyncIterator[Blog])
    assert_type(await qs.ain_bulk(), dict[Any, Blog])
    assert_type(await manager.ain_bulk(), dict[Any, Blog])
    assert_type(await qs.values_list("created_at", flat=True).ain_bulk(), dict[Any, datetime.datetime])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    async for blog in qs:
        assert_type(blog, Blog)


class PathFileField(models.FileField[Any, Path]):
    def from_db_value(self, value: str, expression: object, connection: object) -> Path:
        return Path(value)


class Upload(models.Model):
    logo = models.ImageField()
    doc = models.FileField(null=True)
    path = PathFileField()


def values_read_the_stored_file_name() -> None:
    # only the mypy plugin types `values()` and `values_list()` columns, the stubs return `Any`
    assert_type(Upload.objects.values_list("logo", flat=True).get(), str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Upload.objects.values_list("doc", flat=True).get(), str | None)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Upload.objects.values_list("path", flat=True).get(), Path)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    row = Upload.objects.values("logo", "doc").get()
    assert_type(row["logo"], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(row["doc"], str | None)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    # in_bulk() after values() / values_list() maps each key to the row (Django 6.1+)
    assert_type(Upload.objects.in_bulk(), dict[Any, Upload])
    assert_type(Upload.objects.all().in_bulk(), dict[Any, Upload])
    assert_type(Upload.objects.values("logo").in_bulk()[1]["logo"], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Upload.objects.values_list("logo", flat=True).in_bulk(), dict[Any, str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    named = Upload.objects.values_list(named=True).get()
    assert_type(named.logo, str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(named.doc, str | None)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
