from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models.expressions import Expression
from django.db.models.functions import Lower


def generated_field_accepts_expressions_and_q_objects() -> None:
    models.GeneratedField(expression=Lower("title"), output_field=models.CharField(), db_persist=True)
    models.GeneratedField(expression=models.Q(title=""), output_field=models.BooleanField(), db_persist=True)
    models.GeneratedField(expression=~models.Q(title=""), output_field=models.BooleanField(), db_persist=False)


def generated_field_expression(field: models.GeneratedField) -> None:
    assert_type(field.expression, models.Q | Expression)
