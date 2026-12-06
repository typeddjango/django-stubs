from __future__ import annotations

from typing import assert_type

from django.contrib.auth.models import AbstractBaseUser, User, UserManager
from django.db import models


class MyUser(AbstractBaseUser):
    pass


class Manager(UserManager[MyUser]):
    pass


assert_type(Manager().create_user("username"), MyUser)

assert_type(User.objects, UserManager[User])
assert_type(User.objects.create_superuser("admin"), User)


class WithLinkToUser(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="users",
    )


with_link = WithLinkToUser()
assert_type(with_link.owner, User)
with_link.owner = User()
with_link.owner = None  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # ty: ignore[invalid-assignment]  # pyrefly: ignore[bad-assignment]
