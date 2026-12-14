from abc import ABC, abstractmethod
from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository import InMemoryRepository, Repository
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

Object = Apple
Subject = InMemoryRepository[Object]


class RepositoryTester[T](ABC):
    @pytest.fixture
    def subject(self) -> InMemoryRepository[Object]:
        return self.repository()

    @abstractmethod
    def repository(self) -> Repository[T]:
        pass

    @abstractmethod
    def forge(self) -> ForgerOf[T]:
        pass


class TestRepositoryInMemory(RepositoryTester[Object]):
    def test_should_list_nothing_when_empty(self, subject: Subject) -> None:
        assert len(subject) == 0
        assert list(subject) == []

    def test_should_not_read_unknown(self, subject: Subject) -> None:
        with pytest.raises(DoesNotExistError):
            subject.read(self.forge().unknown_id())

    def test_should_create(self, subject: Subject) -> None:
        item = self.forge().entity()

        assert subject.create(item) == replace(item)

    def test_should_persist(self, subject: Subject) -> None:
        item = self.forge().entity()

        subject.create(item)

        assert subject.read(item.id) == item

    def test_should_not_contain_unknown(
        self,
        subject: Subject,
    ) -> None:
        assert self.forge().entity() not in subject

    def test_should_contain_existing(self, subject: Subject) -> None:
        item = subject.create(self.forge().entity())

        assert item in subject

    def test_should_read_by_custom_field(self, subject: Subject) -> None:
        subject.with_key(AttributeKey("code"))

        item = subject.create(self.forge().entity())

        assert subject.read(item.code) == item

    def test_should_not_duplicate(self, subject: Subject) -> None:
        item = subject.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), code=item.code)
        with pytest.raises(ExistsError) as cm:
            subject.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>"

    @pytest.mark.skip(reason="Removed intentionally")
    def test_should_not_not_duplicate_many_fields(
        self,
        subject: Subject,
    ) -> None:
        item = subject.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), name=item.name, code=item.code)
        with pytest.raises(ExistsError) as cm:
            subject.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>,name<{item.name}>"

    def test_should_list(
        self,
        subject: Subject,
    ) -> None:
        items = self.forge().collection()
        subject.with_seeded(*items)

        assert len(subject) == len(items)
        assert all(item in items for item in subject)

    def test_should_update(self, subject: Subject) -> None:
        item = subject.create(self.forge().entity())
        updated = replace(self.forge().entity(), id=item.id)

        subject.update(updated)

        assert subject.read(item.id) == updated

    def test_should_not_delete_unknown(
        self,
        subject: Subject,
    ) -> None:
        with pytest.raises(DoesNotExistError):
            subject.delete(self.forge().unknown_id())

    def test_should_delete(self, subject: Subject) -> None:
        item = subject.create(self.forge().entity())

        subject.delete(item.id)

        with pytest.raises(DoesNotExistError):
            subject.read(item.id)

    def forge(self) -> ForgerOf[Object]:
        return Forge().apple()

    def repository(self) -> InMemoryRepository[Apple]:
        return (
            InMemoryRepository[Object]()
            .with_key(function=lambda entry: f"code<{entry.code}>")
            .and_key(function=lambda entry: f"name<{entry.name}>")
        )
