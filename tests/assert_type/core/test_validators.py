from __future__ import annotations

import re

from django.core.validators import RegexValidator, URLValidator

# Runtime only checks `scheme in self.schemes`
URLValidator(schemes=["http", "https"])
URLValidator(schemes={"http", "https"})
URLValidator(schemes=frozenset({"git"}))

# The documented default for `flags` is `0`
RegexValidator(r"^\d+$", flags=0)
RegexValidator(r"^\d+$", flags=re.IGNORECASE | re.ASCII)
RegexValidator(r"^\d+$", flags=999)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]


class CaseInsensitiveValidator(RegexValidator):
    flags = re.IGNORECASE
