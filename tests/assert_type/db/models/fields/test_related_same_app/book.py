from __future__ import annotations

from django.db import models


class Book(models.Model):
    publisher = models.ForeignKey(to="Publisher", on_delete=models.CASCADE)
