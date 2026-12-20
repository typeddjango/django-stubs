from collections.abc import Mapping
from datetime import date

from django.utils.functional import _StrOrPromise, _StrPromise

TIME_STRINGS: dict[str, _StrPromise]
TIME_STRINGS_KEYS: list[str]
TIME_CHUNKS: list[int]
MONTHS_DAYS: tuple[int, ...]

def timesince(
    d: date,
    now: date | None = None,
    reversed: bool = False,
    time_strings: Mapping[str, _StrOrPromise] | None = None,
    depth: int = 2,
) -> str: ...
def timeuntil(
    d: date, now: date | None = None, time_strings: Mapping[str, _StrOrPromise] | None = None, depth: int = 2
) -> str: ...
