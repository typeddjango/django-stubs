from typing import Any, Generic, Literal

from django.db import models
from django.forms.forms import BaseForm, Form
from django.forms.models import BaseModelForm, ModelForm
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.utils.datastructures import _ListOrTuple
from django.utils.functional import _StrOrPromise
from django.views.generic.base import ContextMixin, TemplateResponseMixin, View
from django.views.generic.detail import BaseDetailView, SingleObjectMixin, SingleObjectTemplateResponseMixin
from typing_extensions import TypeVar, override

_M = TypeVar("_M", bound=models.Model)
_FormT = TypeVar("_FormT", bound=BaseForm)
_DeleteFormT = TypeVar("_DeleteFormT", bound=BaseForm, default=Form)
_ModelFormT = TypeVar("_ModelFormT", bound=BaseModelForm[Any], default=ModelForm[_M])
_ResponseT_co = TypeVar("_ResponseT_co", bound=HttpResponseBase, covariant=True, default=HttpResponse)

class FormMixin(ContextMixin, Generic[_FormT, _ResponseT_co]):
    initial: dict[str, Any]
    form_class: type[_FormT] | None
    success_url: _StrOrPromise | None = None
    prefix: str | None
    def get_initial(self) -> dict[str, Any]: ...
    def get_prefix(self) -> str | None: ...
    def get_form_class(self) -> type[_FormT]: ...
    def get_form(self, form_class: type[_FormT] | None = ...) -> _FormT: ...
    def get_form_kwargs(self) -> dict[str, Any]: ...
    def get_success_url(self) -> str: ...
    def form_valid(self, form: _FormT) -> _ResponseT_co: ...
    def form_invalid(self, form: _FormT) -> _ResponseT_co: ...
    @override
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]: ...

class ModelFormMixin(
    FormMixin[_ModelFormT, _ResponseT_co], SingleObjectMixin[_M], Generic[_M, _ModelFormT, _ResponseT_co]
):
    fields: _ListOrTuple[str] | Literal["__all__"] | None
    @override
    def get_form_class(self) -> type[_ModelFormT]: ...
    @override
    def get_form_kwargs(self) -> dict[str, Any]: ...
    @override
    def get_success_url(self) -> str: ...
    @override
    def form_valid(self, form: _ModelFormT) -> _ResponseT_co: ...

class ProcessFormView(View, Generic[_ResponseT_co]):
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    def put(self, *args: Any, **kwargs: Any) -> _ResponseT_co: ...

class BaseFormView(FormMixin[_FormT, _ResponseT_co], ProcessFormView[_ResponseT_co]): ...
class FormView(TemplateResponseMixin, BaseFormView[_FormT, _ResponseT_co]): ...

class BaseCreateView(ModelFormMixin[_M, _ModelFormT, _ResponseT_co], ProcessFormView[_ResponseT_co]):
    object: _M | None
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    @override
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...

class CreateView(SingleObjectTemplateResponseMixin, BaseCreateView[_M, _ModelFormT, _ResponseT_co]):
    template_name_suffix: str

class BaseUpdateView(ModelFormMixin[_M, _ModelFormT, _ResponseT_co], ProcessFormView[_ResponseT_co]):
    object: _M
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    @override
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...

class UpdateView(SingleObjectTemplateResponseMixin, BaseUpdateView[_M, _ModelFormT, _ResponseT_co]):
    template_name_suffix: str

class DeletionMixin(Generic[_M, _ResponseT_co]):
    success_url: _StrOrPromise | None = None
    object: _M
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    def delete(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...
    def get_success_url(self) -> str: ...

class BaseDeleteView(
    DeletionMixin[_M, _ResponseT_co],
    FormMixin[_DeleteFormT, _ResponseT_co],
    BaseDetailView[_M, _ResponseT_co],
    Generic[_M, _DeleteFormT, _ResponseT_co],
):
    object: _M

class DeleteView(
    SingleObjectTemplateResponseMixin,
    BaseDeleteView[_M, _DeleteFormT, _ResponseT_co],
    Generic[_M, _DeleteFormT, _ResponseT_co],
):
    object: _M
    template_name_suffix: str
