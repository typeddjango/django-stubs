from __future__ import annotations

from typing import assert_type

from django.utils.functional import _StrPromise
from django.utils.translation import activate, get_language, ngettext, ngettext_lazy, npgettext, npgettext_lazy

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

# Restoring the language works even when none was active: `activate()` ignores `None`
activate(get_language())
