from __future__ import annotations

from typing import Any, assert_type

from django import forms
from django.forms.widgets import Script, Stylesheet
from typing_extensions import override


# User-defined widgets may return any value usable in a template from `format_value`
class IntWidget(forms.Widget):
    @override
    def format_value(self, value: Any) -> int:
        return int(value)


def test_format_value_override(widget: IntWidget) -> None:
    assert_type(widget.format_value("1"), int)


# `forms.Media()` takes the same asset objects as a static `class Media` definition
def test_media_asset_objects() -> None:
    forms.Media(
        css={"all": ["pretty.css", Stylesheet("print.css", media="print")]},
        js=["actions.js", Script("animations.js", type="module")],
    )
    forms.Media(js=[Stylesheet("print.css")])  # type: ignore[list-item]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]
    forms.Media(css={"all": [Script("animations.js")]})  # type: ignore[list-item]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-assignment]  # ty: ignore[invalid-argument-type]


# Widget choices are normalized on assignment, so a mapping is accepted like for a field
def test_choice_widget_choices() -> None:
    months = {1: "January", 2: "February"}
    widget = forms.Select(choices=months)
    widget.choices = months
