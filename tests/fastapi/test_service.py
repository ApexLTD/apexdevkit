from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import pytest
from pypebbles import JsonDict

from apexdevkit.fastapi import RestfulRepository, RestfulResource, RestfulService
from apexdevkit.repository import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge


class _EveryItem(RestfulService[str]):
    def read_all(self) -> Iterable[str]:
        return ["a", "b"]


@dataclass(frozen=True)
class _Filtered(_EveryItem):
    def read_many(self, query: JsonDict) -> Iterable[str]:
        return [query["color"]]


def test_should_read_every_item_when_nothing_is_queried() -> None:
    assert list(_EveryItem().read_many(JsonDict())) == ["a", "b"]


def test_should_not_ignore_a_filter_nobody_implemented() -> None:
    with pytest.raises(NotImplementedError):
        _EveryItem().read_many(JsonDict().with_a(color="red"))


@pytest.mark.parametrize("value", [0, "", False])
def test_should_not_take_a_falsy_filter_for_no_filter(value: object) -> None:
    with pytest.raises(NotImplementedError):
        _EveryItem().read_many(JsonDict().with_a(color=value))


def test_should_filter_with_the_overridden_read_many() -> None:
    assert list(_Filtered().read_many(JsonDict().with_a(color="red"))) == ["red"]


def test_should_read_every_item_of_a_repository_by_default(forge: Forge) -> None:
    apples = [forge.apple().entity(), forge.apple().entity()]
    repository = InMemoryRepository[Apple]()
    for apple in apples:
        repository.create(apple)

    result = RestfulRepository(repository=repository).read_many(JsonDict())

    assert list(result) == apples


class _Positional(RestfulService[Apple]):
    def __init__(self, apple: Apple) -> None:
        self.apple = apple
        self.calls: list[tuple[str, object]] = []

    def read_one(self, item_id: str, /) -> Apple:
        self.calls.append(("read_one", item_id))

        return self.apple

    def update_one(self, item: Apple, /) -> Apple:
        self.calls.append(("update_one", item))

        return item

    def delete_one(self, item_id: str, /) -> Apple:
        self.calls.append(("delete_one", item_id))

        return self.apple


def test_should_call_the_service_with_positional_arguments(forge: Forge) -> None:
    apple = forge.apple().entity()
    service = _Positional(apple)
    resource = RestfulResource(service=service, formatter=Apple.formatter())

    resource.read_one("an-id")
    resource.update_one("an-id")
    resource.delete_one("an-id")

    assert service.calls == [
        ("read_one", "an-id"),
        ("read_one", "an-id"),
        ("update_one", apple),
        ("delete_one", "an-id"),
    ]
