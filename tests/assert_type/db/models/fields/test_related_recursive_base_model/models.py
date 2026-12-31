from __future__ import annotations

from django.db import models


class BaseModel(models.Model):
    pass


class ParkingSpot(BaseModel):
    pass


class Booking(BaseModel):
    parking_spot = models.ForeignKey(to=ParkingSpot, null=True, on_delete=models.SET_NULL)
