from __future__ import annotations

from typing import assert_type

from django.contrib.auth.models import User
from django.core.paginator import Paginator

page = Paginator(User.objects.order_by("pk"), 2).page(1)
assert_type([user for user in page.object_list], list[User])
