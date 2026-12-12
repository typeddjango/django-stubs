from __future__ import annotations

from typing import Any, assert_type

from django.db import models
from django.db.models.query import QuerySet


class Commit(models.Model):
    message = models.CharField(max_length=100)


# `extra(select=...)` is deprecated in Django (RemovedInDjango2029Warning), so
# there is no mypy plugin inferring its keys: the stub keeps the model type
# (`QuerySet[Commit, Any]`) and rows stay `Any`, so selected attributes are
# accessible but untyped.


def extra_select_keeps_the_model_type() -> None:
    queryset = Commit.objects.extra(select={"group_id": "sentry_grouplink.group_id"})
    assert_type(queryset, QuerySet[Commit, Any])
    assert_type(queryset.model, type[Commit])


def extra_select_rows_stay_any() -> None:
    commit = Commit.objects.extra(select={"group_id": "sentry_grouplink.group_id"}).get()
    assert_type(commit.group_id, Any)
    assert_type(commit.message, Any)


def extra_select_with_unknown_columns_stays_permissive() -> None:
    columns: dict[str, str] = {}
    queryset = Commit.objects.extra(select=columns)
    assert_type(queryset.model, type[Commit])
    commits = list(queryset)
    assert_type(commits[0].anything, Any)
