from __future__ import annotations

from typing import Any, assert_type

from django.db import models
from django.db.models.functions import Length


class MyUser(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()


def values_list_simple_field_returns_queryset_of_tuples() -> None:
    assert_type(MyUser.objects.values_list("name").get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(MyUser.objects.values_list("id", "name").get(), tuple[int, str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    values_tuple = MyUser.objects.values_list("name", "age").get()
    assert_type(values_tuple[0], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[1], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    # no fields specified return all fields
    all_values_tuple = MyUser.objects.values_list().get()
    assert_type(all_values_tuple, tuple[int, str, int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    # pk as field
    pk_values = MyUser.objects.values_list("pk").get()
    assert_type(pk_values, tuple[int])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def values_list_field_repetition() -> None:
    # Values tuples can have the same field repeated
    values_tuple = MyUser.objects.values_list("name", "age", "name").get()
    assert_type(values_tuple, tuple[str, int, str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[0], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[1], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[2], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class JSONField(models.TextField):
    pass  # incomplete


class Concrete(models.Model):
    id = models.IntegerField()
    data: models.Field[dict[str, str], dict[str, str]] = JSONField()  # pyright: ignore[reportAssignmentType]  # pyrefly: ignore[bad-assignment]  # ty: ignore[invalid-assignment]


def values_list_types_are_field_types() -> None:
    ret = list(Concrete.objects.values_list("id", "data"))
    assert_type(ret, list[tuple[int, dict[str, str]]])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def values_list_supports_queryset_methods() -> None:
    query = MyUser.objects.values_list("name")
    assert_type(query.order_by("name").get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.distinct("name").get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.distinct().get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.all().get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.filter(age__gt=16).get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.exclude(age__lte=16).get(), tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(query.annotate(name_length=Length("name")).get(), tuple[Any, ...])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


class Publisher(models.Model):
    name = models.CharField(max_length=100)


class Blog(models.Model):
    num_posts = models.IntegerField()
    publisher = models.ForeignKey(to=Publisher, on_delete=models.CASCADE)


class Post(models.Model):
    text = models.CharField(max_length=100)
    blog = models.ForeignKey(to=Blog, on_delete=models.CASCADE)


def values_list_related_model_fields() -> None:
    values_tuple = Post.objects.values_list("blog", "blog__num_posts", "blog__publisher", "blog__publisher__name").get()
    assert_type(values_tuple[0], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[1], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[2], int)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(values_tuple[3], str)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]

    reverse_fields_list = Blog.objects.values_list("post__text").get()
    assert_type(reverse_fields_list, tuple[str])  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
