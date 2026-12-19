from typing import NotRequired, type_check_only

from django.utils.functional import _StrPromise
from typing_extensions import TypedDict

@type_check_only
class _LangInfoEntry(TypedDict, closed=True):
    bidi: bool
    code: str
    name: str
    name_local: str
    name_translated: NotRequired[_StrPromise]
    fallback: NotRequired[list[str]]

LANG_INFO: dict[str, _LangInfoEntry]
