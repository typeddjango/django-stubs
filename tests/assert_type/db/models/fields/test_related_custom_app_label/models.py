from __future__ import annotations

from django.db import models


class MyMain(models.Model):
    user = models.ForeignKey("myapp2__user.MyUser", on_delete=models.CASCADE)
