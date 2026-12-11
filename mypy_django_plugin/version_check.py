from __future__ import annotations

import importlib.metadata
import re
import sys
from typing import Final

# Keep in sync with the `compatible-mypy` extra in `pyproject.toml`
# (enforced by `tests/test_mypy_version_check.py`).
MIN_SUPPORTED_MYPY_VERSION: Final = (1, 16, 0)
MAX_SUPPORTED_MYPY_VERSION_EXCLUSIVE: Final = (2, 5, 0)
SUPPORTED_MYPY_VERSION_SPEC: Final = ">=1.16,<2.5"

_VERSION_RE: Final = re.compile(r"^\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?")

_warned_versions: set[tuple[int, int, int]] = set()


def parse_mypy_version(version: str | None) -> tuple[int, int, int] | None:
    """Parse the leading numeric components of a mypy version, e.g. `1.18.0+dev` -> `(1, 18, 0)`."""
    if not version:
        return None
    match = _VERSION_RE.match(version)
    if match is None:
        return None
    major, minor, patch = match.groups()
    return (int(major or 0), int(minor or 0), int(patch or 0))


def mypy_version_warning(version: str | None) -> str | None:
    """Warning message if `version` is outside the supported range, else `None`. Pure: prints nothing."""
    parsed = parse_mypy_version(version)
    if parsed is None or MIN_SUPPORTED_MYPY_VERSION <= parsed < MAX_SUPPORTED_MYPY_VERSION_EXCLUSIVE:
        return None
    return (
        f"(django-stubs) WARNING: incompatible mypy version {version}: "
        f"this django-stubs supports mypy {SUPPORTED_MYPY_VERSION_SPEC}. "
        "Continuing anyway, but you may hit errors or crashes; "
        "install a compatible version with: pip install 'django-stubs[compatible-mypy]'"
    )


def warn_if_incompatible_mypy(version: str | None) -> str | None:
    """Print the warning for `version` to stderr (once per version per process) and return it, if any.

    Never raises and never blocks the run: being one release ahead of or behind the
    supported range is a supported use case, it just isn't tested by us.
    """
    warning = mypy_version_warning(version)
    if warning is None:
        return None
    parsed = parse_mypy_version(version)
    if parsed is not None:
        if parsed in _warned_versions:
            return warning
        _warned_versions.add(parsed)
    print(warning, file=sys.stderr)
    return warning


def installed_mypy_version() -> str | None:
    try:
        return importlib.metadata.version("mypy")
    except importlib.metadata.PackageNotFoundError:
        return None


def warn_if_installed_mypy_is_incompatible() -> str | None:
    return warn_if_incompatible_mypy(installed_mypy_version())


def reset_warned_mypy_versions() -> None:
    """Forget already-warned versions. Only used by tests; real runs are one mypy process per version."""
    _warned_versions.clear()
