from __future__ import annotations

import sys
import warnings
from datetime import date
from typing import assert_type
from unittest.case import _AssertRaisesContext, _AssertWarnsContext

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.handlers.wsgi import WSGIRequest
from django.forms import DateField, IntegerField
from django.test.client import Client
from django.test.testcases import TestCase, _AssertTemplateNotUsedContext, _AssertTemplateUsedContext


def deprecated_sum(a: int, b: int) -> int:
    warnings.warn("deprecated_sum() is deprecated.", DeprecationWarning, stacklevel=2)
    return a + b


class ExampleTestCase(TestCase):
    def test_method(self) -> None:
        assert_type(self.client, Client)
        resp = self.client.post("/url", {"doit": "srs"}, "application/json", False, True, extra="value")
        assert_type(resp.status_code, int)
        resp.json()
        assert_type(resp.wsgi_request, WSGIRequest)

    def test_assert_template_used(self) -> None:
        response = self.client.get("/url")
        assert_type(self.assertTemplateUsed(response, "template.html"), None)
        with self.assertTemplateUsed("template.html") as ctx:
            assert_type(ctx, _AssertTemplateUsedContext)
        with self.assertTemplateUsed(template_name="template.html") as ctx:
            assert_type(ctx, _AssertTemplateUsedContext)

    def test_assert_template_not_used(self) -> None:
        response = self.client.get("/url")
        assert_type(self.assertTemplateNotUsed(response, "template.html"), None)
        with self.assertTemplateNotUsed("template.html") as ctx:
            assert_type(ctx, _AssertTemplateNotUsedContext)
        with self.assertTemplateNotUsed(template_name="template.html") as ctx:
            assert_type(ctx, _AssertTemplateNotUsedContext)

    def test_assert_queryset_equal(self) -> None:
        users = User.objects.all()
        # `transform` receives the items `qs` yields
        self.assertQuerySetEqual(users, ["admin"], transform=lambda u: u.username)
        self.assertQuerySetEqual(users.values_list("username"), [("admin",)], transform=tuple)
        self.assertQuerySetEqual(users.iterator(), ["admin"], transform=str)

    def test_assert_raises_message(self) -> None:
        with self.assertRaisesMessage(ValidationError, "Enter a valid value.") as cm:
            raise ValidationError("Enter a valid value.", code="invalid")
        assert_type(cm, _AssertRaisesContext[ValidationError])
        assert_type(cm.exception, ValidationError)
        assert_type(self.assertRaisesMessage(ValueError, "bad", int, "x"), None)

        with self.assertRaisesMessage(SystemExit, "1") as exit_cm:
            raise SystemExit(1)
        assert_type(exit_cm.exception, SystemExit)
        self.assertRaisesMessage(SystemExit, "1", sys.exit, 1)

        with self.assertRaisesMessage((TypeError, ValueError), "bad"):
            raise ValueError("bad")
        self.assertRaisesMessage((TypeError, ValueError), "bad", int, "x")

    def test_assert_warns_message(self) -> None:
        with self.assertWarnsMessage(UserWarning, "careful") as cm:
            warnings.warn("careful", UserWarning, stacklevel=1)
        assert_type(cm, _AssertWarnsContext)
        assert_type(self.assertWarnsMessage(UserWarning, "careful", warnings.warn, "careful"), None)

        with self.assertWarnsMessage(DeprecationWarning, "deprecated_sum() is deprecated."):
            result = deprecated_sum(1, 2)
        self.assertEqual(result, 3)

    def test_assert_warns_message_return(self) -> int:
        with self.assertWarnsMessage((UserWarning, DeprecationWarning), "careful"):
            warnings.warn("careful", UserWarning, stacklevel=1)
            return 1

    def test_assert_field_output(self) -> None:
        assert_type(self.assertFieldOutput(IntegerField, {"1": 1}, {"a": ["Enter a whole number."]}), None)
        self.assertFieldOutput(DateField, {"2020-01-02": date(2020, 1, 2)}, {}, empty_value=None)
