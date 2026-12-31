from __future__ import annotations

from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        to="test_related_triple_circular_reference.User", related_name="profile", on_delete=models.CASCADE
    )
