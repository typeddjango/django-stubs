from __future__ import annotations

from django.contrib.gis.db.models.functions import FromWKB, FromWKT
from django.db import models
from django.db.models import F


class Upload(models.Model):
    wkb = models.BinaryField()
    wkt = models.TextField()


def geometry_from_text_and_binary_columns() -> None:
    Upload.objects.annotate(
        from_binary=FromWKB("wkb", srid=4326),
        from_binary_ref=FromWKB(F("wkb"), srid=4326),
        from_text=FromWKT("wkt", srid=4326),
    )
