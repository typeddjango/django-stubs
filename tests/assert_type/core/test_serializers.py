from __future__ import annotations

from typing import TYPE_CHECKING, Any, assert_type

from django.core.serializers.python import Deserializer, Serializer

if TYPE_CHECKING:
    from django.db.models import Model


def test_python_serializer(obj: Model) -> None:
    serializer = Serializer()
    data = serializer.get_dump_object(obj)

    assert_type(data["model"], str)
    assert_type(data["fields"], dict[str, Any])

    assert_type(serializer.objects[0]["model"], str)
    assert_type(serializer.objects[0]["fields"], dict[str, Any])

    Deserializer(serializer.objects)

    objects: list[dict[str, Any]] = [
        {"model": "app.book", "pk": 1, "fields": {}},
    ]
    Deserializer(objects)

    # Support serialization with and without a primary key.
    serializer.objects.append({"model": "app.book", "pk": 1, "fields": {}})
    serializer.objects.append({"model": "app.book", "fields": {}})
