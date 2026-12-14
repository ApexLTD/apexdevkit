from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge

Subject = InMemoryRepository[Apple]


@pytest.fixture
def repository() -> InMemoryRepository[Apple]:
    return (
        InMemoryRepository[Apple]()
        .with_key(function=lambda entry: f"code<{entry.code}>")
        .and_key(function=lambda entry: f"name<{entry.name}>")
    )


def test_should_list_nothing_when_empty(repository: Subject) -> None:
    assert len(repository) == 0
    assert list(repository) == []


def test_should_not_read_unknown(forge: Forge, repository: Subject) -> None:
    unknown_id = forge.apple().unknown_id()

    with pytest.raises(DoesNotExistError):
        repository.read(unknown_id)


def test_should_create(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()

    assert repository.create(item) == replace(item)


def test_should_persist(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()

    repository.create(item)

    assert repository.read(item.id) == item


def test_should_not_contain_unknown(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()

    assert item not in repository


def test_should_contain_existing(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()

    repository.create(item)

    assert item in repository


def test_should_read_by_custom_field(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()
    repository.with_key(AttributeKey("code"))

    repository.create(item)

    assert repository.read(item.code) == item


def test_should_not_duplicate(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()
    repository.with_seeded(item)

    duplicate = replace(forge.apple().entity(), code=item.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == item.id
    assert str(cm.value) == f"code<{item.code}>"


@pytest.mark.skip(reason="Removed intentionally")
def test_should_not_not_duplicate_many_fields(
    forge: Forge, repository: Subject
) -> None:
    item = forge.apple().entity()
    repository.with_seeded(item)

    duplicate = replace(forge.apple().entity(), name=item.name, code=item.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == item.id
    assert str(cm.value) == f"code<{item.code}>,name<{item.name}>"


def test_should_list(forge: Forge, repository: Subject) -> None:
    items = forge.apple().collection()
    repository.with_seeded(*items)

    assert len(repository) == len(items)
    assert all(item in items for item in repository)


def test_should_update(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()
    repository.with_seeded(item)

    updated = replace(forge.apple().entity(), id=item.id)
    repository.update(updated)

    assert repository.read(item.id) == updated


def test_should_not_delete_unknown(forge: Forge, repository: Subject) -> None:
    unknown_id = forge.apple().unknown_id()

    with pytest.raises(DoesNotExistError):
        repository.delete(unknown_id)


def test_should_delete(forge: Forge, repository: Subject) -> None:
    item = forge.apple().entity()
    repository.with_seeded(item)

    repository.delete(item.id)

    with pytest.raises(DoesNotExistError):
        repository.read(item.id)
