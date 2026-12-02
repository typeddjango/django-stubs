from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from django.contrib.auth.models import User
from django.urls import resolve

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse
    from django.urls.resolvers import ResolverMatch


def f(x: ResolverMatch) -> None:
    _func, _args, _kwargs = x  # does not error
    # would be nice but we can't really get this without tuple specialization
    # as `__getitem__` is implemented as `return (..., ...)[...]`
    # assert_type(_func, Callable)


def log_in_with_token(login_token: str | None) -> None: ...


def load_subdomain_token(response: HttpResponse) -> None:
    match = resolve(urlsplit(response["Location"]).path)
    log_in_with_token(match.kwargs["token"])


def get_parent_object(request: HttpRequest) -> User | None:
    if request.resolver_match is None:
        return None
    object_id = request.resolver_match.kwargs.get("object_id")
    if not object_id:
        return None
    return User.objects.filter(pk=object_id).first()
