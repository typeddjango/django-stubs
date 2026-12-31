from __future__ import annotations

from django.contrib.gis.db.models.functions import FromWKB, FromWKT
from django.db.models import F


def from_wkb_and_from_wkt_accept_field_references() -> None:
    FromWKB("wkb", srid=4326)
    FromWKB(F("wkb"), srid=4326)
    FromWKT("wkt", srid=4326)
