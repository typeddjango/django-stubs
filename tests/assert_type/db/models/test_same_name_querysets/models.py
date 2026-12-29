from __future__ import annotations

from typing import assert_type

from django.db import models

from tests.assert_type.db.models.test_same_name_querysets import articles, comments


class Article(models.Model):
    objects = articles.VisibleManager()  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
    visible = articles.VisibleQuerySet.as_manager()  # pyright: ignore[reportUnknownVariableType]


class Comment(models.Model):
    objects = comments.VisibleManager()  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
    visible = comments.VisibleQuerySet.as_manager()  # pyright: ignore[reportUnknownVariableType]


def managers_keep_their_own_queryset() -> None:
    assert_type(Article.objects.all(), articles.VisibleQuerySet[Article])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Article.visible.all(), articles.VisibleQuerySet[Article])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[type-assertion-failure]
    assert_type(Article._default_manager.all(), articles.VisibleQuerySet[Article])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Comment.objects.all(), comments.VisibleQuerySet[Comment])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(Comment.visible.all(), comments.VisibleQuerySet[Comment])  # pyright: ignore[reportAssertTypeFailure, reportUnknownMemberType]  # ty: ignore[type-assertion-failure]
    assert_type(Comment._default_manager.all(), comments.VisibleQuerySet[Comment])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
