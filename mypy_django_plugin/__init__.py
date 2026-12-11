from __future__ import annotations

# Warn about an incompatible mypy *before* any submodule imports mypy internals:
# on an old/new mypy those imports may fail (or the plugin may crash later), and a
# cryptic ImportError/TypeError gives the user no hint that the versions mismatch.
# Stdlib-only check, so it is safe to run even when mypy itself is broken/absent.
from mypy_django_plugin.version_check import warn_if_installed_mypy_is_incompatible

warn_if_installed_mypy_is_incompatible()  # ruff: ignore[non-empty-init-module] -- side effect is the point of this check
