"""Run mypy twice over a project, which yml tests can't express: pytest-mypy-plugins runs mypy once per case."""

from __future__ import annotations

import subprocess
import sys
import textwrap
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content))


def assert_mypy_passes(project_dir: Path) -> None:
    # A new process each run: Django's app registry can only be populated once per process
    result = subprocess.run(
        [sys.executable, "-m", "mypy", "."], cwd=project_dir, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_relation_added_in_another_app_invalidates_cached_model_module(tmp_path: Path) -> None:
    write_file(
        tmp_path / "mypy.ini",
        """
        [mypy]
        plugins = mypy_django_plugin.main

        [mypy.plugins.django-stubs]
        django_settings_module = mysettings
        """,
    )
    write_file(tmp_path / "mysettings.py", 'SECRET_KEY = "1"\nINSTALLED_APPS = ["accounts", "followups"]\n')
    write_file(tmp_path / "accounts" / "__init__.py", "")
    write_file(
        tmp_path / "accounts" / "models.py",
        """
        from django.db import models


        class Organization(models.Model):
            name = models.CharField(max_length=100)
        """,
    )
    write_file(tmp_path / "followups" / "__init__.py", "")
    write_file(tmp_path / "followups" / "models.py", "")
    assert_mypy_passes(tmp_path)

    # `accounts/models.py` doesn't change, so mypy would load `Organization` from the cache of the first run
    write_file(
        tmp_path / "followups" / "models.py",
        """
        from django.db import models

        from accounts.models import Organization


        class Settings(models.Model):
            organization = models.OneToOneField(
                "accounts.Organization", related_name="followup_settings", on_delete=models.CASCADE
            )


        def get_followup_settings(organization: Organization) -> Settings:
            return organization.followup_settings
        """,
    )
    assert_mypy_passes(tmp_path)
