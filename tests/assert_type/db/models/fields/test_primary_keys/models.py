from __future__ import annotations

import uuid
from typing import assert_type

from django.db import models

# pyright has no Django support, it reads `pk` as `Any` and misses `id`:
# https://github.com/typeddjango/django-stubs/issues/579


class Author(models.Model):
    name = models.CharField(max_length=100)


class Translator(Author):
    pass


def implicit_id_is_the_primary_key(author: Author, translator: Translator) -> None:
    assert_type(author.id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]
    assert_type(author.pk, int)  # pyright: ignore[reportAssertTypeFailure]
    assert_type(translator.id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]
    assert_type(translator.pk, int)  # pyright: ignore[reportAssertTypeFailure]


class Magazine(models.Model):
    issn = models.CharField(max_length=9, primary_key=True)


class DigitalMagazine(Magazine):
    pass


def custom_primary_key_replaces_id(magazine: Magazine, digital: DigitalMagazine) -> None:
    assert_type(magazine.pk, str)  # pyright: ignore[reportAssertTypeFailure]
    magazine.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]
    assert_type(digital.pk, str)  # pyright: ignore[reportAssertTypeFailure]
    digital.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]


class Publisher(models.Model):
    id = models.CharField(max_length=13, primary_key=True)


class Imprint(Publisher):
    pass


def explicit_id_keeps_its_type(publisher: Publisher, imprint: Imprint) -> None:
    assert_type(publisher.id, str)
    assert_type(publisher.pk, str)  # pyright: ignore[reportAssertTypeFailure]
    assert_type(imprint.id, str)
    assert_type(imprint.pk, str)  # pyright: ignore[reportAssertTypeFailure]


class Book(models.Model):
    id = models.UUIDField(primary_key=True)
    isbn = models.CharField(max_length=13, unique=True)


class Ebook(models.Model):
    book = models.OneToOneField(Book, on_delete=models.CASCADE, primary_key=True)


class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, primary_key=True)


def relation_primary_key_is_the_related_primary_key(ebook: Ebook, review: Review) -> None:
    # pyrefly misses `<fk>_id` with django-stubs: https://github.com/pyrefly-org/pyrefly/issues/5900
    assert_type(ebook.pk, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure]
    assert_type(ebook.book_id, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    ebook.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]
    assert_type(review.pk, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure]
    assert_type(review.book_id, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    review.id  # type: ignore[attr-defined]  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[missing-attribute]  # ty: ignore[missing-attribute]


class EbookByIsbn(models.Model):
    book = models.OneToOneField(Book, to_field="isbn", on_delete=models.CASCADE, primary_key=True)


class ReviewByIsbn(models.Model):
    book = models.ForeignKey(Book, to_field="isbn", on_delete=models.CASCADE, primary_key=True)


def relation_primary_key_with_to_field_is_the_target_field(ebook: EbookByIsbn, review: ReviewByIsbn) -> None:
    # pyrefly ignores `to_field`: https://github.com/pyrefly-org/pyrefly/issues/5796
    # pyrefly misses `<fk>_id` with django-stubs: https://github.com/pyrefly-org/pyrefly/issues/5900
    assert_type(ebook.pk, str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]
    assert_type(ebook.book_id, str)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    assert_type(review.pk, str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]
    assert_type(review.book_id, str)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]


class EbookReview(models.Model):
    ebook = models.ForeignKey(Ebook, to_field="book", on_delete=models.CASCADE, primary_key=True)


class EbookNote(models.Model):
    ebook = models.ForeignKey(Ebook, on_delete=models.CASCADE)


def relation_to_a_relation_primary_key_is_its_target_field(review: EbookReview, note: EbookNote) -> None:
    # `Ebook.book` is a relation, so Django stores the value of `ebook.book_id`
    # pyrefly misses `<fk>_id` with django-stubs: https://github.com/pyrefly-org/pyrefly/issues/5900
    assert_type(review.pk, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure]
    assert_type(review.ebook_id, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]
    assert_type(note.ebook_id, uuid.UUID)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]


def pk_on_the_model_class_is_not_the_key() -> None:
    # pyrefly reads `Ebook.pk` as `UUID`, so it misses the error
    Ebook.pk.hex  # type: ignore[attr-defined]  # ty: ignore[missing-attribute]


def writes_to_pk_follow_the_primary_key(ebook: Ebook, book: Book) -> None:
    ebook.pk = book.pk
    ebook.pk = book  # type: ignore[assignment]  # pyrefly: ignore[bad-assignment]  # ty: ignore[invalid-assignment]
