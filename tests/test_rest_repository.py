from __future__ import annotations

from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.fastapi.service import RestfulRepository, RestfulResource
from apexdevkit.repository import InMemoryByteStore, InMemoryRepository, Repository
from tests.entities import Animal
from tests.forge import Forge


@pytest.fixture
def repository() -> Repository[Animal]:
    return InMemoryRepository[Animal](InMemoryByteStore())


@pytest.fixture
def service(repository: Repository[Animal]) -> RestfulResource[Animal]:
    return RestfulResource(
        service=RestfulRepository(repository),
        formatter=Animal.formatter(),
    )


def test_should_create_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().cached()

    # When
    result = service.create_one(animal.json())

    # Then
    assert result == animal.json()
    assert repository.read(animal.entity().id) == animal.entity()


def test_should_not_create_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().cached()
    repository.create(animal.entity())

    # Then
    with pytest.raises(ExistsError):
        # When
        service.create_one(animal.json())


def test_should_read_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().cached()
    repository.create(animal.entity())

    # When
    result = service.read_one(animal.entity().id)

    # Then
    assert result == animal.json()


def test_should_not_read_unknown(
    forge: Forge,
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.read_one(animal.id)


def test_should_read_all(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal_1 = forge.animal().cached()
    animal_2 = forge.animal().cached()
    repository.create(animal_1.entity())
    repository.create(animal_2.entity())

    # When
    result = service.read_all()

    # Then
    assert result == [animal_1.json(), animal_2.json()]


def test_should_update_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().cached()
    updated = animal.json().with_a(age=forge.animal().entity().age)
    repository.create(animal.entity())

    # When
    result = service.update_one(animal.entity().id, age=updated.value_of("age").to(int))

    # Then
    assert result == updated
    assert repository.read(animal.entity().id) == Animal.load(updated)


def test_should_not_update_unknown(
    forge: Forge,
    service: RestfulResource[Animal],
) -> None:
    # Given
    updated = forge.animal().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.update_one(updated.id, age=updated.age)


def test_should_replace_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    initial = forge.animal().entity()
    replaced = forge.animal().cached()
    repository.create(initial)

    # When
    result = service.replace_one(replaced.json().with_a(id=initial.id))

    # Then
    assert result == replaced.json().with_a(id=initial.id)
    assert repository.read(initial.id) == replace(replaced.entity(), id=initial.id)


def test_should_not_replace_unknown(
    forge: Forge,
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().json()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.replace_one(animal)


def test_should_delete_one(
    forge: Forge,
    repository: Repository[Animal],
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = repository.create(forge.animal().entity())

    # When
    service.delete_one(animal.id)

    # Then
    assert len(repository) == 0


def test_should_not_delete_unknown(
    forge: Forge,
    service: RestfulResource[Animal],
) -> None:
    # Given
    animal = forge.animal().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.delete_one(animal.id)
