from __future__ import annotations

from typing import assert_type

from tests.assert_type.db.models.fields.test_related_custom_app_label.models import MyMain
from tests.assert_type.db.models.fields.test_related_custom_app_label_user.models import MyUser


def foreign_key_with_custom_app_name() -> None:
    assert_type(MyMain().user, MyUser)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
