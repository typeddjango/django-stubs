from __future__ import annotations

import uuid
from typing import assert_type

from django.db import models

# pyright has no Django support: no automatic `id`, `pk` is `Any`, and each abstract base's own `Meta` conflicts.
# See https://github.com/typeddjango/django-stubs/issues/579
# pyrefly gives abstract models an automatic `id: int` that children inherit, so it misses every `.id` error below.
# See https://github.com/pyrefly-org/pyrefly/issues/5899


class AbstractBook(models.Model):
    title = models.CharField(max_length=200)

    class Meta:
        abstract = True


class Ebook(AbstractBook):
    file_size = models.IntegerField()


class Book(AbstractBook):
    isbn = models.CharField(max_length=13, primary_key=True)


def concrete_children_of_an_abstract_model_get_an_automatic_id(
    abstract: AbstractBook, ebook: Ebook, book: Book
) -> None:
    abstract.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute]
    assert_type(ebook.id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]
    assert_type(ebook.pk, int)  # pyright: ignore[reportAssertTypeFailure]
    book.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute]
    assert_type(book.pk, str)  # pyright: ignore[reportAssertTypeFailure]


class NotAbstract(AbstractBook):
    class Meta(AbstractBook.Meta):
        ordering = ["id"]


class OwnMeta(AbstractBook):
    class Meta:  # pyright: ignore[reportIncompatibleVariableOverride]
        ordering = ["id"]


class StillAbstract(AbstractBook):
    class Meta(AbstractBook.Meta):
        abstract = True


class Options:
    abstract = True


class AbstractFromOptions(models.Model):
    class Meta(Options):
        pass


def django_resets_abstract_on_an_abstract_model_meta(
    not_abstract: NotAbstract, own_meta: OwnMeta, still_abstract: StillAbstract, from_options: AbstractFromOptions
) -> None:
    assert_type(not_abstract.id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]
    assert_type(own_meta.id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]
    still_abstract.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute]
    from_options.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute]


class AbstractHasId(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)

    class Meta:
        abstract = True


class UUIDBook(AbstractHasId, AbstractBook):  # pyright: ignore[reportIncompatibleVariableOverride]
    pass


def inherited_primary_key_is_kept(book: UUIDBook) -> None:
    assert_type(book.id, uuid.UUID)
    assert_type(book.pk, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure]
