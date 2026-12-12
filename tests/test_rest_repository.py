from __future__ import annotations

from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.fastapi.service import (
    RestfulRepository,
    RestfulResource,
)
from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import (
    InMemoryByteStore,
    InMemoryRepository,
    Repository,
)
from tests.entities import Animal
from tests.forgers import FakeAnimal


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
    animal = FakeAnimal().cached()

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
    animal = FakeAnimal().cached()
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
    animal = FakeAnimal().cached()
    repository.create(animal.entity())

    # When
    result = service.read_one(animal.entity().id)

    # Then
    assert result == animal.json()


def test_should_not_read_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal().cached()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.read_one(animal.entity().id)


def test_should_read_all(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal_1 = FakeAnimal().cached()
    animal_2 = FakeAnimal().cached()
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
    initial = FakeAnimal().cached().entity()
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
    replaced = FakeAnimal().cached()
    repository.create(initial)

    # When
    result = service.replace_one(replaced.json().with_a(id=initial.id))

    # Then
    assert result == replaced.json().with_a(id=initial.id)
    assert repository.read(initial.id) == replace(replaced.entity(), id=initial.id)


def test_should_not_replace_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    replaced = FakeAnimal().cached()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.replace_one(replaced.json())


def test_should_delete_one(
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal().cached()
    repository.create(animal.entity())

    # When
    service.delete_one(animal.entity().id)

    # Then
    assert len(repository) == 0


def test_should_not_delete_unknown(
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = FakeAnimal().cached()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.delete_one(animal.entity().id)
