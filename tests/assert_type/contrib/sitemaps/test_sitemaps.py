from __future__ import annotations

from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from typing_extensions import override


def test_items_string_sequence() -> None:
    class StaticViewSitemap(Sitemap[str]):  # pyright: ignore[reportUnusedClass]
        priority = 1
        changefreq = "always"

        @override
        def items(self) -> list[str]:
            return ["home", "about", "contact", "recommendations", "privacy-policy", "blog"]

        @override
        def location(self, item: str) -> str:
            return reverse(item)
