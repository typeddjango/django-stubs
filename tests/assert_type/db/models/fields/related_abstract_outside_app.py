from __future__ import annotations

from django.db import models


class Label(models.Model):
    class Meta:
        app_label = "test_related_bare_model_name"


class OutsideBase(models.Model):
    # This module is in no installed app, so the abstract model has no app label
    label = models.ForeignKey("Label", on_delete=models.CASCADE, related_name="+")
    main_label = models.OneToOneField("Label", on_delete=models.CASCADE, related_name="+")
    labels = models.ManyToManyField("Label", related_name="+")  # pyright: ignore[reportUnknownVariableType]

    class Meta:
        abstract = True
