from abc import ABC
from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

Object = Apple
Subject = InMemoryRepository[Object]


class RepositoryTester[T](ABC):
    def forge(self) -> ForgerOf[T]:
        pass


class TestRepositoryInMemory(RepositoryTester[Object]):
    def test_should_list_nothing_when_empty(self, repository: Subject) -> None:
        assert len(repository) == 0
        assert list(repository) == []

    def test_should_not_read_unknown(self, repository: Subject) -> None:
        with pytest.raises(DoesNotExistError):
            repository.read(self.forge().unknown_id())

    def test_should_create(self, repository: Subject) -> None:
        item = self.forge().entity()

        assert repository.create(item) == replace(item)

    def test_should_persist(self, repository: Subject) -> None:
        item = self.forge().entity()

        repository.create(item)

        assert repository.read(item.id) == item

    def test_should_not_contain_unknown(
        self,
        repository: Subject,
    ) -> None:
        assert self.forge().entity() not in repository

    def test_should_contain_existing(self, repository: Subject) -> None:
        item = repository.create(self.forge().entity())

        assert item in repository

    def test_should_read_by_custom_field(self, repository: Subject) -> None:
        repository.with_key(AttributeKey("code"))

        item = repository.create(self.forge().entity())

        assert repository.read(item.code) == item

    def test_should_not_duplicate(self, repository: Subject) -> None:
        item = repository.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), code=item.code)
        with pytest.raises(ExistsError) as cm:
            repository.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>"

    @pytest.mark.skip(reason="Removed intentionally")
    def test_should_not_not_duplicate_many_fields(
        self,
        repository: Subject,
    ) -> None:
        item = repository.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), name=item.name, code=item.code)
        with pytest.raises(ExistsError) as cm:
            repository.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>,name<{item.name}>"

    def test_should_list(
        self,
        repository: Subject,
    ) -> None:
        items = self.forge().collection()
        repository.with_seeded(*items)

        assert len(repository) == len(items)
        assert all(item in items for item in repository)

    def test_should_update(self, repository: Subject) -> None:
        item = repository.create(self.forge().entity())
        updated = replace(self.forge().entity(), id=item.id)

        repository.update(updated)

        assert repository.read(item.id) == updated

    def test_should_not_delete_unknown(
        self,
        repository: Subject,
    ) -> None:
        with pytest.raises(DoesNotExistError):
            repository.delete(self.forge().unknown_id())

    def test_should_delete(self, repository: Subject) -> None:
        item = repository.create(self.forge().entity())

        repository.delete(item.id)

        with pytest.raises(DoesNotExistError):
            repository.read(item.id)

    def forge(self) -> ForgerOf[Object]:
        return Forge().apple()

    @pytest.fixture
    def repository(self) -> InMemoryRepository[Object]:
        return (
            InMemoryRepository[Object]()
            .with_key(function=lambda entry: f"code<{entry.code}>")
            .and_key(function=lambda entry: f"name<{entry.name}>")
        )
