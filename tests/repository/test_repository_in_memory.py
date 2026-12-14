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

    def forge(self) -> ForgerOf[Object]:
        return Forge().apple()

    def repository(self) -> InMemoryRepository[Apple]:
        return (
            InMemoryRepository[Object]()
            .with_key(function=lambda entry: f"code<{entry.code}>")
            .and_key(function=lambda entry: f"name<{entry.name}>")
        )
