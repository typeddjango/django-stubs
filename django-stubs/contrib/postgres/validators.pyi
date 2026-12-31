from collections.abc import Iterable
from typing import Any

from django.core.validators import MaxLengthValidator, MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db.models.fields import _ErrorMessagesDict, _ErrorMessagesMapping
from django.utils.deconstruct import _Deconstructible

class ArrayMaxLengthValidator(MaxLengthValidator): ...
class ArrayMinLengthValidator(MinLengthValidator): ...

class KeysValidator(_Deconstructible):
    messages: _ErrorMessagesDict
    strict: bool
    def __init__(
        self, keys: Iterable[str], strict: bool = False, messages: _ErrorMessagesMapping | None = None
    ) -> None: ...
    def __call__(self, value: Any) -> None: ...

class RangeMaxValueValidator(MaxValueValidator): ...
class RangeMinValueValidator(MinValueValidator): ...
