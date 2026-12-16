from __future__ import annotations

import uuid
from typing import assert_type

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.contrib.sessions.base_session import AbstractBaseSession
from django.db import models


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)

    class Meta:
        abstract = True


# The abstract contrib bases get no automatic `id` to clash with the UUID primary key.
# pyright rejects the bases' distinct `Meta` classes unless the model inherits them all.
class UUIDBaseUser(AbstractBaseUser, PermissionsMixin, UUIDModel):
    class Meta(AbstractBaseUser.Meta, PermissionsMixin.Meta, UUIDModel.Meta):
        pass


class UUIDUser(AbstractUser, UUIDModel):
    class Meta(AbstractUser.Meta, UUIDModel.Meta):
        pass


class UUIDSession(AbstractBaseSession, UUIDModel):
    class Meta(AbstractBaseSession.Meta, UUIDModel.Meta):
        pass


def uuid_primary_key_is_kept(base_user: UUIDBaseUser, user: UUIDUser, session: UUIDSession) -> None:
    # pyrefly gives the abstract bases an automatic `id: int`: https://github.com/pyrefly-org/pyrefly/issues/5899
    assert_type(base_user.id, uuid.UUID)  # pyrefly: ignore[assert-type]
    assert_type(user.id, uuid.UUID)  # pyrefly: ignore[assert-type]
    assert_type(session.id, uuid.UUID)  # pyrefly: ignore[assert-type]
