from __future__ import annotations

from typing import assert_type

from django.contrib.auth.models import User
from django.core.paginator import AsyncPaginator, Paginator

page = Paginator(User.objects.order_by("pk"), 2).page(1)
assert_type([user for user in page.object_list], list[User])
assert_type(page[0], User)
assert_type(page.object_list[0], User)
assert_type(page.object_list[1:][0], User)
assert_type([user for user in Paginator(User.objects.order_by("pk"), 2).object_list], list[User])


class Rows:
    def __len__(self) -> int:
        return 3

    def __getitem__(self, page: slice) -> list[int]:
        return [0, 1, 2][page]


class CountedRows:
    def count(self) -> int:
        return 3

    def __getitem__(self, page: slice) -> list[int]:
        return [0, 1, 2][page]


class SliceOnlyRows:
    def __getitem__(self, page: slice) -> list[int]:
        return [0, 1, 2][page]


class AsyncCountedRows:
    async def acount(self) -> int:
        return 3

    def __getitem__(self, page: slice) -> list[int]:
        return [0, 1, 2][page]


def paginator_accepts_sliceable_sources_with_len_or_count(ints: list[int], int_tuple: tuple[int, ...]) -> None:
    assert_type(Paginator(Rows(), 2), Paginator[int])
    assert_type(Paginator(CountedRows(), 2), Paginator[int])
    assert_type(Paginator(ints, 2), Paginator[int])
    assert_type(Paginator(int_tuple, 2), Paginator[int])
    assert_type(Paginator(User.objects.order_by("pk"), 2), Paginator[User])
    Paginator(SliceOnlyRows(), 2)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    Paginator(AsyncCountedRows(), 2)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]


def async_paginator_accepts_sliceable_sources_with_len_or_acount() -> None:
    assert_type(AsyncPaginator(Rows(), 2), AsyncPaginator[int])
    assert_type(AsyncPaginator(AsyncCountedRows(), 2), AsyncPaginator[int])
    AsyncPaginator(CountedRows(), 2)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
