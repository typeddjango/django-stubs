from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypedDict, assert_type

from django.db import models
from typing_extensions import TypeVar

if TYPE_CHECKING:
    from django_stubs_ext import WithAnnotations

_Child_co = TypeVar("_Child_co", bound=models.Model, covariant=True)


class Parent(models.Model, Generic[_Child_co]):
    class Meta:
        abstract = True

    def first(self) -> _Child_co:
        raise NotImplementedError


class Child(models.Model):
    pass


class OtherChild(models.Model):
    pass


class Newest(TypedDict):
    newest: int


class Label(TypedDict):
    label: str


def annotated_model_keeps_its_specialization(
    row: WithAnnotations[Parent[Child], Newest],
    other_row: WithAnnotations[Parent[OtherChild], Newest],
) -> None:
    assert_type(row.first(), Child)
    assert_type(other_row.first(), OtherChild)


def chained_annotations_keep_model_and_annotation_types(
    row: WithAnnotations[WithAnnotations[Parent[Child], Newest], Label],
) -> None:
    assert_type(row.first(), Child)
    # Only mypy's Django plugin exposes the annotated attributes.
    assert_type(row.newest, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(row.label, str)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
