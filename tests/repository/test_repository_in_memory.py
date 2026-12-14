from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge

Object = Apple


@pytest.fixture
def item(forge: Forge) -> Object:
    return forge.apple().entity()


@pytest.fixture
def items(forge: Forge) -> list[Object]:
    return forge.apple().collection()


Subject = InMemoryRepository[Object]


@pytest.fixture
def repository() -> InMemoryRepository[Object]:
    return (
        InMemoryRepository[Object]()
        .with_key(function=lambda entry: f"code<{entry.code}>")
        .and_key(function=lambda entry: f"name<{entry.name}>")
    )


def test_should_list_nothing_when_empty(repository: Subject) -> None:
    assert len(repository) == 0
    assert list(repository) == []


def test_should_not_read_unknown(repository: Subject, item: Object) -> None:
    with pytest.raises(DoesNotExistError):
        repository.read(item.id)


def test_should_create(repository: Subject, item: Object) -> None:
    assert repository.create(item) == replace(item)


def test_should_persist(repository: Subject, item: Object) -> None:
    repository.create(item)

    assert repository.read(item.id) == item


def test_should_not_contain_unknown(repository: Subject, item: Object) -> None:
    assert item not in repository


def test_should_contain_existing(repository: Subject, item: Object) -> None:
    repository.create(item)

    assert item in repository


def test_should_read_by_custom_field(repository: Subject, item: Object) -> None:
    repository.with_key(AttributeKey("code"))

    repository.create(item)

    assert repository.read(item.code) == item


def test_should_not_duplicate(repository: Subject, item: Object, forge: Forge) -> None:
    repository.with_seeded(item)

    duplicate = replace(forge.apple().entity(), code=item.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == item.id
    assert str(cm.value) == f"code<{item.code}>"


@pytest.mark.skip(reason="Removed intentionally")
def test_should_not_not_duplicate_many_fields(
    repository: Subject,
    item: Object,
    forge: Forge,
) -> None:
    repository.with_seeded(item)

    duplicate = replace(forge.apple().entity(), name=item.name, code=item.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == item.id
    assert str(cm.value) == f"code<{item.code}>,name<{item.name}>"


def test_should_list(repository: Subject, items: list[Object]) -> None:
    repository.with_seeded(*items)

    assert len(repository) == len(items)
    assert all(item in items for item in repository)


def test_should_update(repository: Subject, item: Object, forge: Forge) -> None:
    repository.with_seeded(item)

    updated = replace(forge.apple().entity(), id=item.id)
    repository.update(updated)

    assert repository.read(item.id) == updated


def test_should_not_delete_unknown(repository: Subject, item: Object) -> None:
    with pytest.raises(DoesNotExistError):
        repository.delete(item.id)


def test_should_delete(repository: Subject, item: Object) -> None:
    repository.with_seeded(item)

    repository.delete(item.id)

    with pytest.raises(DoesNotExistError):
        repository.read(item.id)
