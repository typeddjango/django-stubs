from typing import NotRequired, TypedDict, type_check_only

@type_check_only
class _LangInfoEntry(TypedDict):
    bidi: bool
    code: str
    name: str
    name_local: str
    fallback: NotRequired[list[str]]

LANG_INFO: dict[str, _LangInfoEntry]
