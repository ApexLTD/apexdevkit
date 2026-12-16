from __future__ import annotations

from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.fastapi.service import RestfulRepository, RestfulResource
from apexdevkit.repository import InMemoryRepository, Repository
from tests.entities import Apple
from tests.forge import Forge


@pytest.fixture
def repository() -> Repository[Apple]:
    return InMemoryRepository[Apple]()


@pytest.fixture
def service(repository: Repository[Apple]) -> RestfulResource[Apple]:
    return RestfulResource(
        service=RestfulRepository(repository),
        formatter=Apple.formatter(),
    )


def test_should_create_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().cached()

    # When
    result = service.create_one(item.json())

    # Then
    assert result == item.json()
    assert repository.read(item.entity().id) == item.entity()


def test_should_not_create_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().cached()
    repository.create(item.entity())

    # Then
    with pytest.raises(ExistsError):
        # When
        service.create_one(item.json())


def test_should_read_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().cached()
    repository.create(item.entity())

    # When
    result = service.read_one(item.entity().id)

    # Then
    assert result == item.json()


def test_should_not_read_unknown(
    forge: Forge,
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.read_one(item.id)


def test_should_read_many(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item_1 = forge.apple().cached()
    item_2 = forge.apple().cached()
    repository.create(item_1.entity())
    repository.create(item_2.entity())

    # When
    result = service.read_many()

    # Then
    assert result == [item_1.json(), item_2.json()]


def test_should_update_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().cached()
    updated = item.json().with_a(code=forge.apple().entity().code)
    repository.create(item.entity())

    # When
    result = service.update_one(item.entity().id, code=updated.value_of("code").to(str))

    # Then
    assert result == updated
    assert repository.read(item.entity().id) == Apple.load(updated)


def test_should_not_update_unknown(
    forge: Forge,
    service: RestfulResource[Apple],
) -> None:
    # Given
    updated = forge.apple().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.update_one(updated.id, code=updated.code)


def test_should_replace_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    initial = forge.apple().entity()
    replaced = forge.apple().cached()
    repository.create(initial)

    # When
    result = service.replace_one(replaced.json().with_a(id=initial.id))

    # Then
    assert result == replaced.json().with_a(id=initial.id)
    assert repository.read(initial.id) == replace(replaced.entity(), id=initial.id)


def test_should_not_replace_unknown(
    forge: Forge,
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().json()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.replace_one(item)


def test_should_delete_one(
    forge: Forge,
    repository: Repository[Apple],
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = repository.create(forge.apple().entity())

    # When
    service.delete_one(item.id)

    # Then
    assert len(repository) == 0


def test_should_not_delete_unknown(
    forge: Forge,
    service: RestfulResource[Apple],
) -> None:
    # Given
    item = forge.apple().entity()

    # Then
    with pytest.raises(DoesNotExistError):
        # When
        service.delete_one(item.id)
