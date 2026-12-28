from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import QuerySet

from django_stubs_ext.db.models.manager import RelatedManager


class App(models.Model):
    pass


class View(models.Model):
    app = models.ForeignKey(to=App, on_delete=models.CASCADE, related_name="views")


class View2(View):
    app2 = models.ForeignKey(to=App, on_delete=models.CASCADE, related_name="views2")


def models_related_managers_work_with_direct_model_inheritance_and_with_inheritance_from_other_model() -> None:
    assert_type(App().views, RelatedManager[View, QuerySet[View, View]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
    assert_type(App().views2, RelatedManager[View2, QuerySet[View2, View2]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]


class User(models.Model):
    parent = models.ForeignKey("self", on_delete=models.CASCADE)


def foreign_key_with_self() -> None:
    assert_type(User().parent, User)  # pyright: ignore[reportAssertTypeFailure]  # ty: ignore[type-assertion-failure]
