from __future__ import annotations

from django.apps.config import AppConfig


class MyApp2Config(AppConfig):
    name = "tests.assert_type.db.models.fields.test_related_custom_app_label_user"
    label = "myapp2__user"
