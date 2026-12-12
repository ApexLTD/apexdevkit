from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property
from typing import Any, Callable, Mapping

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.fastapi.service import (
    RestfulRepository,
    RestfulResource,
)
from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import (
    Entity,
    InMemoryByteStore,
    InMemoryRepository,
    Repository,
)
from tests.fake import FakeResource


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int

    @classmethod
    def make(cls, using: Callable[[], Mapping[str, Any]]):
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]) -> Animal:
        return DataclassFormatter(Animal).load(raw)


@dataclass(frozen=True)
class FakeAnimal(FakeResource[Animal]):
    id: str | None = None
    name: str | None = None
    item_type: type[Animal] = field(default=Animal)

    @cached_property
    def _raw(self) -> dict[str, Any]:
        return {
            "id": self.id or self.forge.uuid(),
            "name": self.name or self.forge.text(length=10),
            "age": self.forge.integer(at_most=100000),
            "idempotency_id": None,
        }


@pytest.fixture
def repository() -> Repository[Animal]:
    return InMemoryRepository[Animal](InMemoryByteStore())


@pytest.fixture
def service(repository: Repository[Animal]) -> RestfulResource[Animal]:
    return RestfulResource(
        service=RestfulRepository(repository),
        formatter=DataclassFormatter(Animal),
    )


def test_should_create_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()

    # When
    result = service.create_one(animal.json())

    # Then
    assert result == animal.json()
    assert repository.read(animal.entity().id) == animal.entity()


def test_should_not_create_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()
    repository.create(animal.entity())

    # Then
    with pytest.raises(ExistsError):
        # When
        service.create_one(animal.json())


def test_should_read_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()
    repository.create(animal.entity())

    # When
    result = service.read_one(animal.entity().id)

    # Then
    assert result == animal.json()


def test_should_not_read_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.read_one(animal.entity().id)


def test_should_read_all(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal_1 = FakeAnimal()
    animal_2 = FakeAnimal()
    repository.create(animal_1.entity())
    repository.create(animal_2.entity())

    # When
    result = service.read_all()

    # Then
    assert result == [animal_1.json(), animal_2.json()]


def test_should_update_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    initial = FakeAnimal().entity()
    updated = FakeAnimal().json().with_a(id=initial.id).and_a(name=initial.name)
    repository.create(initial)

    # When
    result = service.update_one(initial.id, age=updated.value_of("age").to(int))

    # Then
    assert result == updated
    assert repository.read(initial.id) == Animal.load(updated)


def test_should_not_update_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    updated = FakeAnimal()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.update_one(updated.entity().id, age=updated.entity().age)


def test_should_replace_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    initial = FakeAnimal().entity()
    replaced = FakeAnimal(id=initial.id)
    repository.create(initial)

    # When
    result = service.replace_one(replaced.json())

    # Then
    assert result == replaced.json()
    assert repository.read(replaced.entity().id) == replaced.entity()


def test_should_not_replace_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    replaced = FakeAnimal()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.replace_one(replaced.json())


def test_should_delete_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()
    repository.create(animal.entity())

    # When
    service.delete_one(animal.entity().id)

    # Then
    assert len(repository) == 0


def test_should_not_delete_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.delete_one(animal.entity().id)
