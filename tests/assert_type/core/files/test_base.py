from __future__ import annotations

import io
from typing import TYPE_CHECKING, assert_type

if TYPE_CHECKING:
    from django.core.files.base import ContentFile, File
    from django.db.models.fields.files import FieldFile


def read_text(file: File[bytes]) -> str:
    return io.TextIOWrapper(file, encoding="utf-8").read()


def read_field_text(file: FieldFile) -> str:
    return io.TextIOWrapper(file, encoding="utf-8").read()


def test_proxied_file_methods(file: File[bytes], text_file: File[str], buffer: bytearray) -> None:
    assert_type(file.read(), bytes)
    assert_type(file.readline(), bytes)
    assert_type(file.readlines(), list[bytes])
    assert_type(file.readinto(buffer), int)
    assert_type(file.write(b"data"), int)
    assert_type(file.write(buffer), int)
    assert_type(file.writelines([b"a", buffer]), None)
    assert_type(file.seek(0), int)
    assert_type(file.tell(), int)
    assert_type(file.truncate(), int)
    assert_type(file.flush(), None)
    assert_type(file.fileno(), int)
    assert_type(file.isatty(), bool)
    assert_type(text_file.read(), str)
    assert_type(text_file.write("data"), int)


def test_content_file_write(content: ContentFile[bytes], buffer: bytearray) -> None:
    assert_type(content.write(buffer), int)
