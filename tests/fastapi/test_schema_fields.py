from __future__ import annotations

from pypebbles import FluentDict

from apexdevkit.fastapi.schema import EmptyFields, SchemaFields
from tests.appler.infra.rest import AppleFields


class _NoQuery(SchemaFields):
    def readable(self) -> FluentDict[type]:
        return FluentDict[type]().with_a(id=str).and_a(color=str)


def test_should_have_no_readable_fields() -> None:
    assert dict(EmptyFields().readable()) == {}


def test_should_have_no_writable_fields() -> None:
    assert dict(EmptyFields().writable()) == {}


def test_should_have_no_editable_fields() -> None:
    assert dict(EmptyFields().editable()) == {}


def test_should_have_no_queryable_fields() -> None:
    assert dict(EmptyFields().queryable()) == {}


def test_should_not_query_the_readable_fields_by_default() -> None:
    assert dict(AppleFields().readable()) != {}
    assert dict(_NoQuery().queryable()) == {}
