from __future__ import annotations

from django.db import models


class Base(models.Model):
    # "Publisher" is declared in another module of the app
    publisher = models.ForeignKey("Publisher", on_delete=models.CASCADE, related_name="+")
    owner = models.OneToOneField("Publisher", on_delete=models.CASCADE, related_name="+")
    publishers = models.ManyToManyField("Publisher", related_name="+")  # pyright: ignore[reportUnknownVariableType]

    class Meta:
        abstract = True
