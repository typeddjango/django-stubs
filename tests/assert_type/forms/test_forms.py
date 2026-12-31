from __future__ import annotations

from typing import TYPE_CHECKING, Any, assert_type

from django import forms
from django.contrib.messages.views import SuccessMessageMixin
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import HttpResponseBase
from django.views.generic.edit import FormMixin

if TYPE_CHECKING:
    from django.forms import Form


def test_in_operator(form: Form, field: str) -> None:
    # Valid: str field name
    assert_type(field in form, bool)

    # Invalid: non-str types should error
    _ = 123 in form  # type: ignore[operator]  # pyright: ignore[reportOperatorIssue]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[unsupported-operator]
    _ = None in form  # type: ignore[operator]  # pyright: ignore[reportOperatorIssue]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[unsupported-operator]
    _ = b"field" in form  # type: ignore[operator]  # pyright: ignore[reportOperatorIssue]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[unsupported-operator]


# SuccessMessageMixin is compatible with FormMixin
class FormFirstView(FormMixin[Any], SuccessMessageMixin[Any]):
    pass


class SuccessMessageFirstView(SuccessMessageMixin[Any], FormMixin[Any]):
    pass


# Also when `form_valid` does not return an `HttpResponse`
class DownloadFormFirstView(FormMixin[Any, HttpResponseBase], SuccessMessageMixin[Any, HttpResponseBase]):
    pass


class DownloadSuccessMessageFirstView(SuccessMessageMixin[Any, HttpResponseBase], FormMixin[Any, HttpResponseBase]):
    pass


class UploadForm(forms.Form):
    file = forms.FileField()


# Tests commonly bind uploaded files from a plain dict
def test_files_from_dict() -> None:
    UploadForm({}, {"file": SimpleUploadedFile("test.txt", b"content")})
