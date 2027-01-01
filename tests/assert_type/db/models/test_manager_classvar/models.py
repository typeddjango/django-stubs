"""Overriding a manager of a base model without an annotation.

Regression test for https://github.com/typeddjango/django-stubs/issues/1712.
"""

from __future__ import annotations

from typing import ClassVar, Self, assert_type

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class Base(models.Model):
    objects: ClassVar[models.Manager[Self]] = models.Manager()

    class Meta:
        abstract = True


class CategoryManager(models.Manager["Category"]):
    pass


class Category(Base):
    objects = CategoryManager()  # ty: ignore[invalid-assignment]


class BlogQuerySet(models.QuerySet["Blog"]):
    def active(self) -> Self:
        return self


class Blog(Base):
    objects = models.Manager.from_queryset(BlogQuerySet)()  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]


class PostQuerySet(models.QuerySet["Post"]):
    def active(self) -> Self:
        return self


class Post(Base):
    objects = PostQuerySet.as_manager()  # ty: ignore[invalid-assignment]


# No manager is declared here, so `objects` is the one that Django adds
class Concrete(models.Model):
    pass


class ConcreteChildManager(models.Manager["ConcreteChild"]):
    pass


class ConcreteChild(Concrete):
    objects = ConcreteChildManager()


class User(AbstractUser):
    objects = UserManager()  # pyright: ignore[reportUnknownVariableType]  # pyrefly: ignore[bad-override]


class Publication(models.Model):
    # Annotated without `ClassVar`, so the override below must stay an instance variable for mypy
    objects: models.Manager[Self] = models.Manager()

    class Meta:
        abstract = True


class Article(Publication):
    objects = models.Manager()  # pyright: ignore[reportUnknownVariableType]


def manager_override_keeps_the_type_of_the_manager() -> None:
    assert_type(Category.objects, CategoryManager)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
    assert_type(ConcreteChild.objects, ConcreteChildManager)
    assert_type(User.objects, UserManager[User])  # pyrefly: ignore[assert-type]
    assert_type(Article.objects, models.Manager[Article])  # pyrefly: ignore[assert-type]


def dynamic_manager_override_keeps_the_queryset_methods() -> None:
    assert_type(Blog.objects.active().get(), Blog)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure, reportAttributeAccessIssue]  # pyrefly: ignore[assert-type, missing-attribute]  # ty: ignore[type-assertion-failure, missing-attribute]
    assert_type(Post.objects.active().get(), Post)  # pyright: ignore[reportUnknownMemberType, reportAssertTypeFailure, reportAttributeAccessIssue]  # ty: ignore[type-assertion-failure, missing-attribute]
