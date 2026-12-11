from __future__ import annotations

import tomllib
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest import mock

import pytest

from mypy_django_plugin import version_check
from mypy_django_plugin.version_check import (
    SUPPORTED_MYPY_VERSION_SPEC,
    installed_mypy_version,
    mypy_version_warning,
    parse_mypy_version,
    warn_if_incompatible_mypy,
)

if TYPE_CHECKING:
    from collections.abc import Generator


@pytest.fixture(autouse=True)
def _reset_warned_versions() -> Generator[None, None, None]:
    version_check.reset_warned_mypy_versions()
    yield
    version_check.reset_warned_mypy_versions()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param("1.16.0", (1, 16, 0), id="plain"),
        pytest.param("2.4.1", (2, 4, 1), id="2.x"),
        pytest.param("1.16", (1, 16, 0), id="missing patch"),
        pytest.param("1", (1, 0, 0), id="major only"),
        pytest.param("v1.17.0", (1, 17, 0), id="v prefix"),
        pytest.param(" 1.18.0", (1, 18, 0), id="leading space"),
        pytest.param("1.18.0+dev.123", (1, 18, 0), id="dev build"),
        pytest.param("2.5.0rc1", (2, 5, 0), id="rc suffix"),
        pytest.param(None, None, id="none"),
        pytest.param("", None, id="empty"),
        pytest.param("not-a-version", None, id="garbage"),
    ],
)
def test_parse_mypy_version(raw: str | None, expected: tuple[int, int, int] | None) -> None:
    assert parse_mypy_version(raw) == expected


@pytest.mark.parametrize(
    "version",
    [
        pytest.param("1.16.0", id="min boundary"),
        pytest.param("1.16.1", id="just above min"),
        pytest.param("1.19.9", id="middle"),
        pytest.param("2.0.0", id="2.0"),
        pytest.param("2.4.9", id="just below max"),
        pytest.param("1.18.0+dev.1", id="dev build inside range"),
        pytest.param(None, id="unknown"),
        pytest.param("", id="empty"),
        pytest.param("garbage", id="unparseable"),
    ],
)
def test_compatible_versions_do_not_warn(version: str | None) -> None:
    assert mypy_version_warning(version) is None


@pytest.mark.parametrize(
    "version",
    [
        pytest.param("1.15.9", id="one release below min"),
        pytest.param("1.13.0", id="well below min"),
        pytest.param("0.971", id="ancient"),
        pytest.param("2.5.0", id="at exclusive max"),
        pytest.param("2.5.0rc1", id="rc of exclusive max"),
        pytest.param("2.6.0", id="one release above max"),
        pytest.param("3.0.0", id="future major"),
    ],
)
def test_incompatible_versions_warn(version: str) -> None:
    warning = mypy_version_warning(version)

    assert warning is not None
    assert version in warning
    assert SUPPORTED_MYPY_VERSION_SPEC in warning
    assert "compatible-mypy" in warning
    # Non-fatal by design: one release ahead/behind must remain usable.
    assert "Continuing anyway" in warning


def test_supported_range_matches_pyproject() -> None:
    """The constants must not drift from the `compatible-mypy` extra users install."""
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    if not pyproject.is_file():
        pytest.skip("pyproject.toml not present (installed package)")

    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    (spec,) = data["project"]["optional-dependencies"]["compatible-mypy"]
    assert spec == f"mypy{SUPPORTED_MYPY_VERSION_SPEC}"


def test_warn_prints_once_per_version_to_stderr(capsys: Any) -> None:
    first = warn_if_incompatible_mypy("1.15.0")
    second = warn_if_incompatible_mypy("1.15.0")
    # Same parsed version in a different format is also deduped.
    third = warn_if_incompatible_mypy("1.15")

    assert first is not None
    assert second == first
    assert third is not None

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == first + "\n"


def test_warn_prints_for_each_distinct_version(capsys: Any) -> None:
    warn_if_incompatible_mypy("1.15.0")
    warn_if_incompatible_mypy("2.5.0")

    err = capsys.readouterr().err
    assert err.count("(django-stubs) WARNING:") == 2
    assert "1.15.0" in err
    assert "2.5.0" in err


def test_warn_is_silent_for_compatible_version(capsys: Any) -> None:
    assert warn_if_incompatible_mypy("1.18.0") is None
    assert capsys.readouterr().err == ""


def test_installed_mypy_version_missing_package() -> None:
    with mock.patch.object(
        version_check.importlib.metadata, "version", side_effect=version_check.importlib.metadata.PackageNotFoundError
    ):
        assert installed_mypy_version() is None


def test_warn_if_installed_uses_metadata_version(capsys: Any) -> None:
    with mock.patch.object(version_check.importlib.metadata, "version", return_value="1.15.0"):
        warning = version_check.warn_if_installed_mypy_is_incompatible()

    assert warning is not None
    assert "1.15.0" in capsys.readouterr().err


def test_plugin_entry_point_warns_but_still_returns_plugin(capsys: Any) -> None:
    from mypy_django_plugin.main import NewSemanalDjangoPlugin, plugin

    assert plugin("1.15.0") is NewSemanalDjangoPlugin

    err = capsys.readouterr().err
    assert "(django-stubs) WARNING:" in err
    assert "1.15.0" in err


def test_plugin_entry_point_silent_for_compatible_version(capsys: Any) -> None:
    from mypy_django_plugin.main import NewSemanalDjangoPlugin, plugin

    # The minimum supported version.
    assert plugin("1.16.0") is NewSemanalDjangoPlugin
    assert capsys.readouterr().err == ""
