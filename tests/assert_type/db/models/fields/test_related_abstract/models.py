from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import QuerySet

from django_stubs_ext.db.models.manager import RelatedManager


class MyUser(models.Model):
    pass


class LibraryEntity(models.Model):
    registered_by_user = models.ForeignKey(MyUser, on_delete=models.CASCADE)

    class Meta:
        abstract = True


class Book(LibraryEntity):
    pass


class Article(LibraryEntity):
    pass


def test_foreign_key_from_superclass_inherits_correctly() -> None:
    assert_type(Book().registered_by_user, MyUser)
    assert_type(Article().registered_by_user, MyUser)

    user = MyUser()
    assert_type(user.book_set, RelatedManager[Book, QuerySet[Book, Book]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(user.article_set, RelatedManager[Article, QuerySet[Article, Article]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[missing-attribute, type-assertion-failure]


class AbstractUser(models.Model):
    parent = models.ForeignKey("self", on_delete=models.CASCADE)
    parent2 = models.ForeignKey("self", null=True, on_delete=models.CASCADE)

    class Meta:
        abstract = True


class User(AbstractUser):
    pass


def resolve_primary_keys_for_foreign_keys_with_abstract_self_model() -> None:
    assert_type(User().parent, AbstractUser)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(User().parent_id, int)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[type-assertion-failure]

    assert_type(User().parent2, AbstractUser | None)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(User().parent2_id, int | None)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[type-assertion-failure]
