from typing import Any, Generic, overload

from django.db import models
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.views.generic.base import ContextMixin, TemplateResponseMixin, View
from typing_extensions import TypeVar

_M = TypeVar("_M", bound=models.Model)
_ResponseT_co = TypeVar("_ResponseT_co", bound=HttpResponseBase, covariant=True, default=HttpResponse)

class SingleObjectMixin(ContextMixin, Generic[_M]):
    model: type[_M]
    queryset: models.query.QuerySet[_M] | None
    slug_field: str
    context_object_name: str | None
    slug_url_kwarg: str
    pk_url_kwarg: str
    query_pk_and_slug: bool
    def get_object(self, queryset: models.query.QuerySet[_M] | None = ...) -> _M: ...
    def get_queryset(self) -> models.query.QuerySet[_M]: ...
    def get_slug_field(self) -> str: ...
    @overload
    def get_context_object_name(self, obj: _M) -> str: ...
    @overload
    def get_context_object_name(self, obj: Any) -> str | None: ...

class BaseDetailView(SingleObjectMixin[_M], View, Generic[_M, _ResponseT_co]):
    object: _M
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> _ResponseT_co: ...

class SingleObjectTemplateResponseMixin(TemplateResponseMixin):
    template_name_field: str | None
    template_name_suffix: str

class DetailView(SingleObjectTemplateResponseMixin, BaseDetailView[_M, _ResponseT_co]): ...
