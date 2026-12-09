from __future__ import annotations

from django.test.testcases import DatabaseOperationForbidden


def check_exception() -> AssertionError:
    return DatabaseOperationForbidden("Database access forbidden")
