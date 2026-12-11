"""Run mypy twice over a project, which yml tests can't express: pytest-mypy-plugins runs mypy once per case."""

from __future__ import annotations

import subprocess
import sys
import textwrap
from typing import TYPE_CHECKING

import pytest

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


@pytest.mark.parametrize(
    ("related_model", "related_model_module", "related_model_class"),
    [
        ("accounts.Organization", "accounts.models", "Organization"),
        ("auth.User", "django.contrib.auth.models", "User"),
    ],
)
def test_relation_added_in_another_app_invalidates_cached_model_module(
    tmp_path: Path, related_model: str, related_model_module: str, related_model_class: str
) -> None:
    write_file(
        tmp_path / "mypy.ini",
        """
        [mypy]
        plugins = mypy_django_plugin.main

        [mypy.plugins.django-stubs]
        django_settings_module = mysettings
        """,
    )
    # The same apps in both runs, so the `INSTALLED_APPS` part of the cache key can't invalidate anything
    write_file(
        tmp_path / "mysettings.py",
        """
        SECRET_KEY = "1"
        INSTALLED_APPS = ["django.contrib.contenttypes", "django.contrib.auth", "accounts", "followups"]
        """,
    )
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

    # The related model's module doesn't change, so mypy would load it from the cache of the first run
    write_file(
        tmp_path / "followups" / "models.py",
        f"""
        from django.db import models

        from {related_model_module} import {related_model_class}


        class Settings(models.Model):
            owner = models.OneToOneField("{related_model}", related_name="followup_settings", on_delete=models.CASCADE)


        def get_followup_settings(owner: {related_model_class}) -> Settings:
            return owner.followup_settings
        """,
    )
    assert_mypy_passes(tmp_path)
