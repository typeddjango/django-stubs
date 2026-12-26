from __future__ import annotations

from django.db.models import DateTimeField
from django.db.models.functions import Cast, Coalesce
from django.utils import timezone

# A plain Python value is wrapped in a `Value()`
Coalesce("updated", Cast(timezone.now(), DateTimeField()))
