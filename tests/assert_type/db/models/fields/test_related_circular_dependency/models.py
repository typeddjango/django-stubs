from __future__ import annotations

from typing import assert_type

from django.db import models
from django.db.models import QuerySet

from django_stubs_ext.db.models.manager import RelatedManager


class App(models.Model):
    def method(self) -> None:
        assert_type(self.views, RelatedManager[View, QuerySet[View, View]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
        assert_type(self.members, RelatedManager[Member, QuerySet[Member, Member]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
        assert_type(self.sheets, RelatedManager[Sheet, QuerySet[Sheet, Sheet]])  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]
        assert_type(self.profile, Profile)  # pyright: ignore[reportAssertTypeFailure, reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute, type-assertion-failure]


class View(models.Model):
    app = models.ForeignKey(to=App, related_name="views", on_delete=models.CASCADE)


class Member(models.Model):
    app = models.ForeignKey(related_name="members", on_delete=models.CASCADE, to=App)


class Sheet(models.Model):
    app = models.ForeignKey(App, related_name="sheets", on_delete=models.CASCADE)


class Profile(models.Model):
    app = models.OneToOneField(App, related_name="profile", on_delete=models.CASCADE)
