from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Self

from apexdevkit.formatter import DataclassFormatter, PreSetFormatter
from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Plain(Entity):
    name: str


@dataclass(frozen=True, kw_only=True)
class Shouting(Plain):
    @classmethod
    def load(cls, raw: Mapping[str, Any]) -> Self:
        return super().load({**raw, "name": str(raw["name"]).upper()})


@dataclass(frozen=True, kw_only=True)
class Fixed(Plain):
    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return super().formatter().with_nested(name=PreSetFormatter(loaded="fixed"))


def test_should_load_an_entity_from_a_mapping() -> None:
    assert Plain.load({"name": "apple"}).name == "apple"


def test_should_make_an_entity_from_what_the_maker_returns() -> None:
    assert Plain.make(lambda: {"name": "apple"}).name == "apple"


def test_should_make_an_entity_through_the_load_of_its_subclass() -> None:
    assert Shouting.make(lambda: {"name": "apple"}).name == "APPLE"


def test_should_load_an_entity_through_the_formatter_of_its_subclass() -> None:
    assert Fixed.load({"name": "apple"}).name == "fixed"
