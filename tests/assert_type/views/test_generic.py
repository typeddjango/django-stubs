from __future__ import annotations

from io import BytesIO
from typing import Any, assert_type

from django import forms
from django.db import models
from django.db.models import F
from django.db.models.functions import Upper
from django.http import FileResponse, HttpRequest, HttpResponse, HttpResponseBase, StreamingHttpResponse
from django.test import RequestFactory
from django.views.generic.dates import ArchiveIndexView, DateDetailView
from django.views.generic.detail import DetailView, SingleObjectMixin
from django.views.generic.edit import CreateView, DeleteView, FormView, UpdateView
from django.views.generic.list import ListView
from typing_extensions import override


class MyModel(models.Model): ...


class MyDetailView(SingleObjectMixin[MyModel]): ...


detail_view = MyDetailView()
assert_type(detail_view.model, type[MyModel])
assert_type(detail_view.queryset, models.QuerySet[MyModel, MyModel] | None)
assert_type(detail_view.get_context_object_name(MyModel()), str)
assert_type(detail_view.get_context_object_name(1), str | None)


class MyListView(ListView[MyModel]): ...


list_view = MyListView()
assert_type(list_view.model, type[MyModel] | None)
assert_type(list_view.queryset, models.QuerySet[MyModel, MyModel] | None)
assert_type(list_view.get_context_object_name(models.QuerySet[MyModel]()), str)
assert_type(list_view.get_context_object_name(MyModel()), str | None)
assert_type(list_view.get_context_object_name(1), str | None)
assert_type(len(list_view.object_list), int)
assert_type(list_view.object_list[0], MyModel)
assert_type([obj for obj in list_view.object_list], list[MyModel])


class ConfirmForm(forms.Form): ...


class MyDeleteView(DeleteView[MyModel, ConfirmForm]): ...


delete_view = MyDeleteView()
assert_type(delete_view.get_form_class(), type[ConfirmForm])
assert_type(delete_view.get_form(), ConfirmForm)


# When no form type parameter is given, the form types default to what Django provides at runtime.
class SimpleCreateView(CreateView[MyModel]):
    model = MyModel
    fields = "__all__"


simple_create_view = SimpleCreateView()
assert_type(simple_create_view.get_form_class(), type[forms.ModelForm[MyModel]])
assert_type(simple_create_view.get_form(), forms.ModelForm[MyModel])


class SimpleUpdateView(UpdateView[MyModel]):
    model = MyModel
    fields = "__all__"


simple_update_view = SimpleUpdateView()
assert_type(simple_update_view.get_form_class(), type[forms.ModelForm[MyModel]])
assert_type(simple_update_view.get_form(), forms.ModelForm[MyModel])


class SimpleDeleteView(DeleteView[MyModel]):
    model = MyModel


simple_delete_view = SimpleDeleteView()
assert_type(simple_delete_view.get_form_class(), type[forms.Form])
assert_type(simple_delete_view.get_form(), forms.Form)


class MyOrderedListView(ListView[MyModel]):
    ordering = [Upper("id")]


class MyMixedOrderingListView(ListView[MyModel]):
    ordering = ["-id", F("id").asc()]


class MyArchiveIndexView(ArchiveIndexView[MyModel]): ...


archived = MyArchiveIndexView().get_dated_items()[1]
assert_type([obj for obj in archived], list[MyModel])


request = RequestFactory().get("/")


class BareListView(ListView): ...  # pyright: ignore[reportMissingTypeArgument]


# When no response type parameter is given, the response type defaults to `HttpResponse`.
def response_type_defaults_to_http_response(view: BareListView, form: forms.ModelForm[MyModel]) -> None:
    assert_type(view.get(request), HttpResponse)
    assert_type(list_view.get(request), HttpResponse)
    assert_type(simple_create_view.post(request), HttpResponse)
    assert_type(simple_create_view.form_valid(form), HttpResponse)


class SuperGetListView(ListView[MyModel]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        return super().get(request, *args, **kwargs)


# `FileResponse` and `StreamingHttpResponse` are not `HttpResponse` subclasses, the wider type is opt-in.
class DownloadListView(ListView[MyModel, HttpResponseBase]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if "download" in request.GET:
            return FileResponse(BytesIO(b"report"))
        return super().get(request, *args, **kwargs)


class StreamingDetailView(DetailView[MyModel, HttpResponseBase]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> StreamingHttpResponse:
        return StreamingHttpResponse([b"report"])


class DownloadFormView(FormView[ConfirmForm, HttpResponseBase]):
    @override
    def form_valid(self, form: ConfirmForm) -> FileResponse:
        return FileResponse(BytesIO(b"report"))


class DownloadCreateView(CreateView[MyModel, forms.ModelForm[MyModel], HttpResponseBase]):
    @override
    def form_valid(self, form: forms.ModelForm[MyModel]) -> FileResponse:
        return FileResponse(BytesIO(b"report"))


class DownloadDeleteView(DeleteView[MyModel, ConfirmForm, HttpResponseBase]):
    @override
    def form_valid(self, form: ConfirmForm) -> FileResponse:
        return FileResponse(BytesIO(b"report"))


class DownloadArchiveIndexView(ArchiveIndexView[MyModel, HttpResponseBase]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> FileResponse:
        return FileResponse(BytesIO(b"report"))


# `post` returns the response of `form_valid` or `form_invalid`, `put` the one of `post`.
def response_type_reaches_every_handler(
    form_view: DownloadFormView,
    create_view: DownloadCreateView,
    update_view: UpdateView[MyModel, forms.ModelForm[MyModel], HttpResponseBase],
    delete_view: DownloadDeleteView,
    date_detail_view: DateDetailView[MyModel, HttpResponseBase],
) -> None:
    assert_type(form_view.get(request), HttpResponseBase)
    assert_type(form_view.post(request), HttpResponseBase)
    assert_type(form_view.put(request), HttpResponseBase)
    assert_type(form_view.form_invalid(ConfirmForm()), HttpResponseBase)
    assert_type(create_view.get(request), HttpResponseBase)
    assert_type(create_view.post(request), HttpResponseBase)
    assert_type(update_view.get(request), HttpResponseBase)
    assert_type(update_view.post(request), HttpResponseBase)
    assert_type(delete_view.post(request), HttpResponseBase)
    assert_type(delete_view.delete(request), HttpResponseBase)
    assert_type(date_detail_view.get(request), HttpResponseBase)


# A view that returns an `HttpResponse` is accepted where the wider type is expected.
wide_list_view: ListView[MyModel, HttpResponseBase] = list_view


class NotOptedInListView(ListView[MyModel]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> FileResponse:  # type: ignore[override]  # pyright: ignore[reportIncompatibleMethodOverride]  # pyrefly: ignore[bad-override]  # ty: ignore[incompatible-method-override]
        return FileResponse(BytesIO(b"report"))


class NotAResponseListView(ListView[MyModel, HttpResponseBase]):
    @override
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> str:  # type: ignore[override]  # pyright: ignore[reportIncompatibleMethodOverride]  # pyrefly: ignore[bad-override]  # ty: ignore[incompatible-method-override]
        return "report"


class NotAResponseTypeListView(ListView[MyModel, str]): ...  # type: ignore[type-var]  # pyright: ignore[reportInvalidTypeArguments]  # pyrefly: ignore[bad-specialization]  # ty: ignore[invalid-type-arguments]
