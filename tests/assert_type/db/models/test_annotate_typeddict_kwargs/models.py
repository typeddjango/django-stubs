from __future__ import annotations

from typing import Any, NotRequired, Required, TypedDict, assert_type

from django.db import models
from django.db.models import CharField, Count, Func, QuerySet
from typing_extensions import ReadOnly
from typing_extensions import TypedDict as ClosableTypedDict

from django_stubs_ext import WithAnnotations


class User(models.Model):
    username = models.CharField(max_length=100)


class Names(ClosableTypedDict, closed=True):
    lower_name: Func[CharField[str, str]]
    initial: NotRequired[Func[CharField[str, str]]]


class NonTotalNames(ClosableTypedDict, closed=True, total=False):
    lower_name: Required[Func[CharField[str, str]]]
    initial: Func[CharField[str, str]]


class ClosedReadOnlyNames(ClosableTypedDict, closed=True):
    lower_name: ReadOnly[Func[CharField[str, str]]]
    initial: NotRequired[Func[CharField[str, str]]]


class Counts(ClosableTypedDict, closed=True):
    post_count: Count


class AnnotatedNames(TypedDict):
    lower_name: str
    initial: NotRequired[str]


class AnnotatedNamesAndCounts(AnnotatedNames):
    id__count: int
    post_count: int
    extra: int


class NamesRow(TypedDict):
    id: int
    lower_name: str
    initial: NotRequired[str]


class AnnotatedNamesRow(TypedDict):
    id: int
    lower_name: Any
    initial: NotRequired[Any]


def unpacked_typeddict_annotates_like_keywords(
    names: Names, non_total: NonTotalNames, closed_read_only: ClosedReadOnlyNames
) -> None:
    assert_type(User.objects.annotate(**names), QuerySet[WithAnnotations[User, AnnotatedNames]])
    assert_type(User.objects.annotate(**non_total), QuerySet[WithAnnotations[User, AnnotatedNames]])
    assert_type(User.objects.annotate(**closed_read_only), QuerySet[WithAnnotations[User, AnnotatedNames]])


def unpacked_typeddicts_mix_with_other_arguments(names: Names, counts: Counts) -> None:
    users = User.objects.annotate(Count("id"), **names, **counts, extra=Count("id"))
    assert_type(users, QuerySet[WithAnnotations[User, AnnotatedNamesAndCounts]])


def values_rows_keep_not_required_keys(names: Names) -> None:
    # only the mypy plugin types `values()` rows, the stubs return `dict[str, Any]`
    assert_type(User.objects.values("id", **names), QuerySet[User, NamesRow])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    annotated_rows = User.objects.values("id").annotate(**names)
    assert_type(annotated_rows, QuerySet[WithAnnotations[User, AnnotatedNames], AnnotatedNamesRow])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
