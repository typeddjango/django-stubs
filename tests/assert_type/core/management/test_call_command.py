from __future__ import annotations

from typing import assert_type

from django.core.management import call_command

assert_type(call_command("sqlmigrate", "app", "0001"), str)
assert_type(call_command("migrate"), str | None)
