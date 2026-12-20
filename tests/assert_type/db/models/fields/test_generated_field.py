from __future__ import annotations

from django.db import models
from django.db.models.functions import Lower


def generated_field_accepts_expressions_f_and_q_objects() -> None:
    models.GeneratedField(expression=Lower("title"), output_field=models.CharField(), db_persist=True)
    models.GeneratedField(expression=models.F("date"), output_field=models.DateField(), db_persist=True)
    models.GeneratedField(expression=models.Q(title=""), output_field=models.BooleanField(), db_persist=True)
    models.GeneratedField(expression=~models.Q(title=""), output_field=models.BooleanField(), db_persist=False)
