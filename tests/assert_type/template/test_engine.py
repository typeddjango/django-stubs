from __future__ import annotations

from os import PathLike
from pathlib import Path
from typing import assert_type

from django.template import Engine
from django.template.backends.django import DjangoTemplates

BASE_DIR = Path(__file__).resolve().parent

engine = Engine(dirs=[BASE_DIR / "templates", "/srv/templates"])
assert_type(engine.dirs, list[str | PathLike[str]])

backend = DjangoTemplates(
    {
        "NAME": "django",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {},
    }
)
assert_type(backend.dirs, list[str | PathLike[str]])
assert_type(backend.template_dirs, tuple[str | PathLike[str], ...])
