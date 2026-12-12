from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.entities import Company
from tests.forge import Forge


def test_should_not_read_unknown(forge: Forge) -> None:
    unknown_id = forge.company().unknown_id()

    repository = InMemoryRepository[Company]()

    with pytest.raises(DoesNotExistError):
        repository.read(unknown_id)


def test_should_persist(forge: Forge) -> None:
    company = forge.company().entity()
    repository = InMemoryRepository[Company]()

    repository.create(company)

    assert repository.read(company.id) == company


def test_should_not_contain_unknown(forge: Forge) -> None:
    company = forge.company().entity()

    repository = InMemoryRepository[Company]()

    assert company not in repository


def test_should_not_contain_non_entity(forge: Forge) -> None:
    repository = InMemoryRepository[Company]()

    assert forge.company().unknown_id() not in repository


def test_should_contain_existing(forge: Forge) -> None:
    company = forge.company().entity()
    repository = InMemoryRepository[Company]()

    repository.create(company)

    assert company in repository


def test_should_read_by_custom_field(forge: Forge) -> None:
    company = forge.company().entity()
    repository = InMemoryRepository[Company]().with_key(AttributeKey("code"))

    repository.create(company)

    assert repository.read(company.code) == company


def test_should_not_duplicate(forge: Forge) -> None:
    company = forge.company().entity()
    repository = (
        InMemoryRepository[Company]()
        .with_key(function=lambda item: f"code<{item.code}>")
        .and_seeded(company)
    )

    duplicate = replace(forge.company().entity(), code=company.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == company.id
    assert str(cm.value) == f"code<{company.code}>"


@pytest.mark.skip(reason="Removed intentionally")
def test_should_not_not_duplicate_many_fields(forge: Forge) -> None:
    company = forge.company().entity()
    repository = (
        InMemoryRepository[Company]()
        .with_key(function=lambda item: f"code<{item.code}>")
        .and_key(function=lambda item: f"name<{item.name}>")
        .and_seeded(company)
    )

    duplicate = replace(forge.company().entity(), name=company.name, code=company.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == company.id
    assert str(cm.value) == f"code<{company.code}>,name<{company.name}>"


def test_should_list(forge: Forge) -> None:
    companies = forge.company().collection()
    repository = InMemoryRepository[Company]().and_seeded(*companies)

    assert len(repository) == len(companies)
    assert all(company in companies for company in repository)


def test_should_update(forge: Forge) -> None:
    company = forge.company().entity()
    repository = InMemoryRepository[Company]().with_seeded(company)

    updated = replace(forge.company().entity(), id=company.id)
    repository.update(updated)

    assert repository.read(company.id) == updated


def test_should_not_delete_unknown(forge: Forge) -> None:
    unknown_id = forge.company().unknown_id()

    with pytest.raises(DoesNotExistError):
        InMemoryRepository[Company]().delete(unknown_id)


def test_should_delete(forge: Forge) -> None:
    company = forge.company().entity()
    repository = InMemoryRepository[Company]().with_seeded(company)

    repository.delete(company.id)

    with pytest.raises(DoesNotExistError):
        repository.read(company.id)
