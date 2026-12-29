from __future__ import annotations

from django.db import models


class App(models.Model):
    owner = models.ForeignKey(
        to="test_related_triple_circular_reference.User", on_delete=models.CASCADE, related_name="apps"
    )
