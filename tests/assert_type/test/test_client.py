from __future__ import annotations

from typing import Any, assert_type

from django.core.handlers.asgi import ASGIRequest
from django.core.handlers.wsgi import WSGIRequest
from django.http import HttpRequest, HttpResponse, StreamingHttpResponse
from django.template.base import Template
from django.test.client import AsyncClient, AsyncRequestFactory, Client, RequestFactory, conditional_content_removal
from django.test.utils import ContextList

from django_stubs_ext import AsyncClientResponse, ClientResponse

# Client response attributes
client = Client()
response = client.get("foo")
assert_type(response, ClientResponse)
assert_type(response.wsgi_request, WSGIRequest)
assert_type(response.request, dict[str, Any])
assert_type(response.templates, list[Template])
assert_type(response.client, Client)
assert_type(response.context, ContextList | dict[str, Any])
assert_type(response.context_data, dict[str, Any] | None)
assert_type(response.content, bytes)
assert_type(response.redirect_chain, list[tuple[str, int]])
assert_type(response.text, str)
response.json()
# Only raises if the request recorded an exception
assert_type(client.check_exception(response), None)


# Async client response attributes
async def test_async_client() -> None:
    async_client = AsyncClient()
    response = await async_client.get("foo")
    assert_type(response, AsyncClientResponse)
    assert_type(response.asgi_request, ASGIRequest)
    assert_type(response.request, dict[str, Any])
    assert_type(response.templates, list[Template])
    assert_type(response.client, AsyncClient)
    assert_type(response.context, ContextList | dict[str, Any])
    assert_type(response.context_data, dict[str, Any] | None)
    assert_type(response.content, bytes)
    assert_type(response.redirect_chain, list[tuple[str, int]])
    response.json()


# Request factories
factory = RequestFactory()
assert_type(factory.get("foo"), WSGIRequest)

async_factory = AsyncRequestFactory()
assert_type(async_factory.get("foo"), ASGIRequest)


# conditional_content_removal returns the response it was given
def test_conditional_content_removal(
    request: HttpRequest, response: HttpResponse, streaming: StreamingHttpResponse
) -> None:
    assert_type(conditional_content_removal(request, response), HttpResponse)
    assert_type(conditional_content_removal(request, streaming), StreamingHttpResponse)
