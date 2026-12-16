from __future__ import annotations

from apexdevkit.fastapi.schema import EmptyFields


def test_should_have_no_readable_fields() -> None:
    assert dict(EmptyFields().readable()) == {}


def test_should_have_no_writable_fields() -> None:
    assert dict(EmptyFields().writable()) == {}


def test_should_have_no_editable_fields() -> None:
    assert dict(EmptyFields().editable()) == {}
