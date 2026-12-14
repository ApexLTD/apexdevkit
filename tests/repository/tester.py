from abc import ABC, abstractmethod
from dataclasses import replace
from functools import cached_property

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.repository import Entity, Repository
from tests.forgers import ForgerOf


class RepositoryTester[T: Entity](ABC):
    def test_should_list_nothing_when_empty(self) -> None:
        assert len(self.subject) == 0
        assert list(self.subject) == []

    def test_should_list(self) -> None:
        items = self.forge().collection()

        for item in items:
            self.subject.create(item)

        assert len(self.subject) == len(items)
        assert all(item in items for item in self.subject)

    def test_should_not_read_unknown(self) -> None:
        with pytest.raises(DoesNotExistError):
            self.subject.read(self.forge().unknown_id())

    def test_should_create(self) -> None:
        item = self.forge().entity()

        assert self.subject.create(item) == replace(item)

    def test_should_persist(self) -> None:
        item = self.forge().entity()

        self.subject.create(item)

        assert item in self.subject
        assert self.subject.read(item.id) == item

    def test_should_not_duplicate(self) -> None:
        item = self.subject.create(self.forge().entity())

        with pytest.raises(ExistsError) as cm:
            self.subject.create(item)

        assert cm.value.item == replace(item)

    def test_should_update(self) -> None:
        item = self.subject.create(self.forge().entity())
        updated = replace(self.forge().entity(), id=item.id)

        self.subject.update(updated)

        assert self.subject.read(item.id) == updated

    def test_should_delete(self) -> None:
        item = self.subject.create(self.forge().entity())

        self.subject.delete(item.id)

        assert item not in self.subject

    @cached_property
    def subject(self) -> Repository[T]:
        return self.repository()

    @abstractmethod
    def repository(self) -> Repository[T]:
        pass

    @abstractmethod
    def forge(self) -> ForgerOf[T]:
        pass
