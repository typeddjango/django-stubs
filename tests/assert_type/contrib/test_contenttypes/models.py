from __future__ import annotations

import sys
from typing import Any, assert_type

from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation, ReverseGenericManyToOneDescriptor
from django.contrib.contenttypes.models import ContentType
from django.db import models

from django_stubs_ext.db.models.manager import RelatedManager

# `GenericForeignKeyDescriptor` is only available in Django 6.1+ but we test against Django 5.2.x
# on Python < 3.12, so only run these tests for newer Python versions to avoid lots of issues with
# different type checkers complaining when attempting to fall back to `GenericForeignKey`
# when `ImportError` is raised.
if sys.version_info >= (3, 12):
    from django.contrib.contenttypes.fields import GenericForeignKeyDescriptor

    class TaggedItem(models.Model):
        tag = models.SlugField()
        content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
        object_id = models.PositiveBigIntegerField()
        content_object = GenericForeignKey("content_type", "object_id")

    def test_generic_foreign_key_descriptor() -> None:
        assert_type(TaggedItem().content_object, Any | None)
        assert_type(TaggedItem.content_object, GenericForeignKeyDescriptor)

    class Bookmark(models.Model):
        tags = GenericRelation(TaggedItem)

    class BookmarkWithAnyRelation(models.Model):
        tags: GenericRelation[Any] = GenericRelation(TaggedItem)

    def test_generic_relation() -> None:
        assert_type(Bookmark().tags, RelatedManager[TaggedItem])
        assert_type(Bookmark.tags, ReverseGenericManyToOneDescriptor[TaggedItem])

    def test_generic_relation_value_from_object(field: GenericRelation[TaggedItem]) -> None:
        assert_type(field.value_from_object(Bookmark()), RelatedManager[TaggedItem])

    def test_generic_relation_descriptor_with_any_type_argument() -> None:
        assert_type(BookmarkWithAnyRelation.tags, ReverseGenericManyToOneDescriptor[Any])
        assert_type(BookmarkWithAnyRelation().tags, RelatedManager[Any])

    def test_generic_relation_rejects_direct_assignment() -> None:
        Bookmark().tags = [TaggedItem()]  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # pyrefly: ignore[bad-argument-type]
