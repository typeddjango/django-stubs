from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import assert_type

from django.http import HttpRequest, QueryDict
from django.http.request import HttpHeaders, _ImmutableQueryDict

from django_stubs_ext import MutableHttpRequest

q = QueryDict("", False)
# Test constructor overloads -- Mutable
assert_type(QueryDict("querystring", True), QueryDict)
assert_type(QueryDict("querystring", mutable=True), QueryDict)

# Test constructor overloads -- Immutable
assert_type(QueryDict(), _ImmutableQueryDict)
assert_type(QueryDict("querystring"), _ImmutableQueryDict)
assert_type(QueryDict("querystring", False), _ImmutableQueryDict)
assert_type(QueryDict("querystring", mutable=False), _ImmutableQueryDict)


# Test ImmutableQueryDict
q = QueryDict()
assert_type(q["a"], str)
assert_type(q.get("a"), str | None)
assert_type(q.items(), Iterator[tuple[str, str | list[object]]])
assert_type(q.getlist("a"), list[str])  # ty: ignore[type-assertion-failure]
assert_type(q.lists(), Iterable[tuple[str, list[str]]])

# Test MutableQueryDict
mut_q = QueryDict(mutable=True)
mut_q["a"] = "3"
mut_q["a"] = ["1", "2"]  # type: ignore[assignment]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[unsupported-operation]  # ty: ignore[invalid-assignment]

assert_type(mut_q.pop("a"), list[str])
assert_type(mut_q.pop("a", 12), list[str] | int)  # ty: ignore[type-assertion-failure]
assert_type(mut_q.popitem(), tuple[str, list[str]])


# Test MutableHttpRequest helper
request = MutableHttpRequest()
assert_type(request, MutableHttpRequest)
request.GET["foo"] = "bar"
request.POST.setdefault("foo", "bar")

# get_signed_cookie raises unless a default is given
assert_type(request.get_signed_cookie("k"), str)
assert_type(request.get_signed_cookie("k", salt="s"), str)
assert_type(request.get_signed_cookie("k", None), str | None)


def signed_cookie_default(default: int) -> None:
    assert_type(request.get_signed_cookie("k", default=default, salt="s"), str | int)


def request_headers_are_strings(request: HttpRequest) -> None:
    assert_type(request.headers.get("X-Foo"), str | None)
    assert_type(request.headers["X-Foo"], str)


# Header name conversion keeps the values
assert_type(HttpHeaders.to_wsgi_names({"X-Foo": "bar"}), dict[str, str])
assert_type(HttpHeaders.to_asgi_names({"X-Foo": 1}), dict[str, int])
