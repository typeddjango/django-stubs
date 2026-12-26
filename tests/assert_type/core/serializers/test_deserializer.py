from __future__ import annotations

import io
from typing import TYPE_CHECKING, Any

from django.core.serializers.base import Deserializer as BaseDeserializer
from django.core.serializers.pyyaml import Deserializer as YamlDeserializer
from django.core.serializers.xml_serializer import Deserializer as XmlDeserializer

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from django.core.serializers.python import Serializer as PythonSerializer


def test_base_deserializer_valid(
    mappings: Iterable[Mapping[str, Any]],
    python_serializer: PythonSerializer,
) -> None:
    BaseDeserializer("data")
    BaseDeserializer(b"data")
    BaseDeserializer(io.StringIO("data"))
    BaseDeserializer(io.BytesIO(b"data"))
    BaseDeserializer([{"model": "app.model", "fields": {}}])
    BaseDeserializer(mappings)
    BaseDeserializer(python_serializer.objects)


def test_base_deserializer_invalid(
    ints: list[int],
    strs: list[str],
    int_key_dicts: list[dict[int, str]],
    single_mapping: dict[str, Any],
) -> None:
    BaseDeserializer(123)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    BaseDeserializer(None)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    BaseDeserializer(ints)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    BaseDeserializer(strs)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    BaseDeserializer(int_key_dicts)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    BaseDeserializer(single_mapping)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]


def test_stream_only_deserializers(mappings: Iterable[Mapping[str, Any]]) -> None:
    YamlDeserializer("data")
    YamlDeserializer(b"data")
    YamlDeserializer(io.StringIO("data"))
    YamlDeserializer(io.BytesIO(b"data"))
    YamlDeserializer(mappings)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    YamlDeserializer(123)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]

    XmlDeserializer("data")
    XmlDeserializer(b"data")
    XmlDeserializer(io.StringIO("data"))
    XmlDeserializer(io.BytesIO(b"data"))
    XmlDeserializer(mappings)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    XmlDeserializer(123)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
