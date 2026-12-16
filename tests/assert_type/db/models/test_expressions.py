from __future__ import annotations

import datetime
from decimal import Decimal
from typing import assert_type

from django.db.models import F, IntegerField, Model, QuerySet, Subquery
from django.db.models.expressions import CombinedExpression

now = datetime.datetime.now()
delta = datetime.timedelta(seconds=10)

assert_type(F("x") + now, CombinedExpression)
assert_type(now + F("x"), CombinedExpression)
assert_type(F("x") + delta, CombinedExpression)
assert_type(delta + F("x"), CombinedExpression)
assert_type(F("x") + 1, CombinedExpression)
assert_type(1 + F("x"), CombinedExpression)
assert_type(F("x") + 1.5, CombinedExpression)
assert_type(F("x") + Decimal(1), CombinedExpression)
assert_type(F("x") + F("y"), CombinedExpression)
assert_type(F("x") + "_suffix", CombinedExpression)
assert_type("prefix_" + F("x"), CombinedExpression)
assert_type(F("x") + None, CombinedExpression)
assert_type(None + F("x"), CombinedExpression)

assert_type(F("x") - now, CombinedExpression)
assert_type(now - F("x"), CombinedExpression)
assert_type(F("x") - delta, CombinedExpression)
assert_type(delta - F("x"), CombinedExpression)
assert_type(F("x") - 1, CombinedExpression)
assert_type(1 - F("x"), CombinedExpression)
assert_type(F("x") - 1.5, CombinedExpression)
assert_type(F("x") - Decimal(1), CombinedExpression)
assert_type(F("x") - F("y"), CombinedExpression)
assert_type(F("x") - None, CombinedExpression)
assert_type(None - F("x"), CombinedExpression)

assert_type(F("x").bitand(1), CombinedExpression)
assert_type(F("x").bitand("ff:ff:ff:00:00:00"), CombinedExpression)
assert_type(F("x").bitand(F("y")), CombinedExpression)
assert_type(F("x").bitor(F("y")), CombinedExpression)
assert_type(F("x").bitxor(F("y")), CombinedExpression)
assert_type(F("x").bitleftshift(F("y")), CombinedExpression)
assert_type(F("x").bitrightshift(F("y")), CombinedExpression)
F("x").bitand(1.5)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]


def subquery_output_field(rows: QuerySet[Model]) -> None:
    def expect_subquery(query: Subquery) -> None:
        return None

    def latest_id() -> Subquery[IntegerField]:
        return Subquery(rows.values("id")[:1], output_field=IntegerField())

    expect_subquery(latest_id())
    assert_type(latest_id().output_field, IntegerField)
