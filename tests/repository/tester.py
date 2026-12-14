from abc import ABC, abstractmethod
from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError
from apexdevkit.repository import Repository
from tests.forgers import ForgerOf


class RepositoryTester[T](ABC):
    def test_should_list_nothing_when_empty(self, subject: Repository[T]) -> None:
        assert len(subject) == 0
        assert list(subject) == []

    def test_should_list(self, subject: Repository[T]) -> None:
        items = self.forge().collection()

        for item in items:
            subject.create(item)

        assert len(subject) == len(items)
        assert all(item in items for item in subject)

    def test_should_not_read_unknown(self, subject: Repository[T]) -> None:
        with pytest.raises(DoesNotExistError):
            subject.read(self.forge().unknown_id())

    def test_should_create(self, subject: Repository[T]) -> None:
        item = self.forge().entity()

        assert subject.create(item) == replace(item)

    def test_should_persist(self, subject: Repository[T]) -> None:
        item = self.forge().entity()

        subject.create(item)

        assert item in subject
        assert subject.read(item.id) == item

    def test_should_update(self, subject: Repository[T]) -> None:
        item = subject.create(self.forge().entity())
        updated = replace(self.forge().entity(), id=item.id)

        subject.update(updated)

        assert subject.read(item.id) == updated

    def test_should_not_delete_unknown(self, subject: Repository[T]) -> None:
        with pytest.raises(DoesNotExistError):
            subject.delete(self.forge().unknown_id())

    def test_should_delete(self, subject: Repository[T]) -> None:
        item = subject.create(self.forge().entity())

        subject.delete(item.id)

        assert item not in subject

    @pytest.fixture
    def subject(self) -> Repository[T]:
        return self.repository()

    @abstractmethod
    def repository(self) -> Repository[T]:
        pass

    @abstractmethod
    def forge(self) -> ForgerOf[T]:
        pass
