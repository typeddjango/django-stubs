from __future__ import annotations

from typing import assert_type

from django.utils.functional import _StrPromise
from django.utils.translation import get_language_info, ngettext, ngettext_lazy, npgettext, npgettext_lazy

# ngettext / npgettext accept float
assert_type(ngettext("apple", "apples", 1.0), str)
assert_type(npgettext("fruit", "apple", "apples", 1.0), str)

# lazy variants also accept str and None (deferred number resolution)
assert_type(ngettext_lazy("apple", "apples", 1), _StrPromise)
assert_type(ngettext_lazy("apple", "apples", "count"), _StrPromise)
assert_type(ngettext_lazy("apple", "apples"), _StrPromise)
assert_type(npgettext_lazy("fruit", "apple", "apples", 1), _StrPromise)
assert_type(npgettext_lazy("fruit", "apple", "apples", "count"), _StrPromise)
assert_type(npgettext_lazy("fruit", "apple", "apples"), _StrPromise)

# get_language_info returns the LANG_INFO entry plus the lazily translated name
info = get_language_info("pt-br")
assert_type(info["bidi"], bool)
assert_type(info["code"], str)
assert_type(info["name"], str)
assert_type(info["name_local"], str)
assert_type(info["name_translated"], _StrPromise)
info["fallback"]  # type: ignore[typeddict-item]  # pyright: ignore[reportGeneralTypeIssues]  # pyrefly: ignore[bad-typed-dict-key]  # ty: ignore[invalid-typed-dict-key]
