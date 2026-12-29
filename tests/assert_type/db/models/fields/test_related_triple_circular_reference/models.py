from __future__ import annotations

from typing import assert_type

from .app import App as App
from .profile import Profile as Profile
from .user import User as User


def models_triple_circular_reference() -> None:
    assert_type(App().owner, User)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(App().owner.profile, Profile)  # pyright: ignore[reportAssertTypeFailure]  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
