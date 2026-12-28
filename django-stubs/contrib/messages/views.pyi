from typing import Generic

from django.forms.forms import BaseForm
from django.http.response import HttpResponse, HttpResponseBase
from django.utils.functional import _StrOrPromise
from typing_extensions import TypeVar

_F = TypeVar("_F", bound=BaseForm)
_ResponseT_co = TypeVar("_ResponseT_co", bound=HttpResponseBase, covariant=True, default=HttpResponse)

class SuccessMessageMixin(Generic[_F, _ResponseT_co]):
    success_message: _StrOrPromise
    def form_valid(self, form: _F) -> _ResponseT_co: ...
    def get_success_message(self, cleaned_data: dict[str, str]) -> _StrOrPromise: ...
