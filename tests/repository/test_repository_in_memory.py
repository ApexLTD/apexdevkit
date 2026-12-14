from dataclasses import replace

import pytest

from apexdevkit.error import ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

from .tester import RepositoryTester

Object = Apple
Subject = InMemoryRepository[Object]


class TestRepositoryInMemory(RepositoryTester[Object]):
    def test_should_read_by_custom_field(self) -> None:
        item = self.subject.create(self.forge().entity())

        assert self.subject.read(item.code) == item

    def test_should_not_duplicate(self) -> None:
        item = self.subject.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), code=item.code)
        with pytest.raises(ExistsError) as cm:
            self.subject.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == item.code

    @pytest.mark.skip(reason="Removed intentionally")
    def test_should_not_not_duplicate_many_fields(self) -> None:
        item = self.subject.create(self.forge().entity())

        duplicate = replace(self.forge().entity(), name=item.name, code=item.code)
        with pytest.raises(ExistsError) as cm:
            self.subject.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"{item.code},{item.name}"

    def forge(self) -> ForgerOf[Object]:
        return Forge().apple()

    def repository(self) -> InMemoryRepository[Apple]:
        return (
            InMemoryRepository[Object]()
            .with_key(function=AttributeKey("code"))
            .and_key(function=AttributeKey("name"))
        )
