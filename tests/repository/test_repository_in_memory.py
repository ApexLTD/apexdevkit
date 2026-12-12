from dataclasses import replace
from uuid import uuid4

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.repository.data import CompanyForger, CompanyInMemoryItem


def test_should_not_read_unknown() -> None:
    unknown_id = CompanyForger().unknown_id()

    repository = InMemoryRepository[CompanyInMemoryItem]()

    with pytest.raises(DoesNotExistError):
        repository.read(unknown_id)


def test_should_persist() -> None:
    company = CompanyForger().entity()
    repository = InMemoryRepository[CompanyInMemoryItem]()

    repository.create(company)

    assert repository.read(company.id) == company


def test_should_not_contain_unknown() -> None:
    company = CompanyForger().entity()

    repository = InMemoryRepository[CompanyInMemoryItem]()

    assert company not in repository


def test_should_not_contain_non_entity() -> None:
    repository = InMemoryRepository[CompanyInMemoryItem]()

    assert uuid4() not in repository


def test_should_contain_existing() -> None:
    company = CompanyForger().entity()
    repository = InMemoryRepository[CompanyInMemoryItem]()

    repository.create(company)

    assert company in repository


def test_should_read_by_custom_field() -> None:
    company = CompanyForger().entity()
    repository = InMemoryRepository[CompanyInMemoryItem]().with_key(
        AttributeKey("code")
    )

    repository.create(company)

    assert repository.read(company.code) == company


def test_should_not_duplicate() -> None:
    company = CompanyForger().entity()
    repository = (
        InMemoryRepository[CompanyInMemoryItem]()
        .with_key(function=lambda item: f"code<{item.code}>")
        .and_seeded(company)
    )

    duplicate = replace(CompanyForger().entity(), code=company.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == company.id
    assert str(cm.value) == f"code<{company.code}>"


@pytest.mark.skip(reason="Removed intentionally")
def test_should_not_not_duplicate_many_fields() -> None:
    company = CompanyForger().entity()
    repository = (
        InMemoryRepository[CompanyInMemoryItem]()
        .with_key(function=lambda item: f"code<{item.code}>")
        .and_key(function=lambda item: f"name<{item.name}>")
        .and_seeded(company)
    )

    duplicate = replace(CompanyForger().entity(), name=company.name, code=company.code)
    with pytest.raises(ExistsError) as cm:
        repository.create(duplicate)

    assert cm.value.id == company.id
    assert str(cm.value) == f"code<{company.code}>,name<{company.name}>"


def test_should_list() -> None:
    companies = CompanyForger().collection()
    repository = InMemoryRepository[CompanyInMemoryItem]().and_seeded(*companies)

    assert len(repository) == len(companies)
    assert all(company in companies for company in repository)


def test_should_update() -> None:
    company = CompanyForger().entity()
    repository = InMemoryRepository[CompanyInMemoryItem]().with_seeded(company)

    updated = replace(CompanyForger().entity(), id=company.id)
    repository.update(updated)

    assert repository.read(company.id) == updated


def test_should_not_delete_unknown() -> None:
    unknown_id = CompanyForger().unknown_id()

    with pytest.raises(DoesNotExistError):
        InMemoryRepository[CompanyInMemoryItem]().delete(unknown_id)


def test_should_delete() -> None:
    company = CompanyForger().entity()
    repository = InMemoryRepository[CompanyInMemoryItem]().with_seeded(company)

    repository.delete(company.id)

    with pytest.raises(DoesNotExistError):
        repository.read(company.id)
