from dataclasses import replace

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.in_memory import InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

Object = Apple


@pytest.fixture
def forge() -> ForgerOf[Object]:
    return Forge().apple()


Subject = InMemoryRepository[Object]


@pytest.fixture
def repository() -> InMemoryRepository[Object]:
    return (
        InMemoryRepository[Object]()
        .with_key(function=lambda entry: f"code<{entry.code}>")
        .and_key(function=lambda entry: f"name<{entry.name}>")
    )


class TestRepositoryInMemory:
    def test_should_list_nothing_when_empty(self, repository: Subject) -> None:
        assert len(repository) == 0
        assert list(repository) == []

    def test_should_not_read_unknown(
        self, forge: ForgerOf[Object], repository: Subject
    ) -> None:
        with pytest.raises(DoesNotExistError):
            repository.read(forge.unknown_id())

    def test_should_create(self, forge: ForgerOf[Object], repository: Subject) -> None:
        item = forge.entity()

        assert repository.create(item) == replace(item)

    def test_should_persist(self, forge: ForgerOf[Object], repository: Subject) -> None:
        item = forge.entity()

        repository.create(item)

        assert repository.read(item.id) == item

    def test_should_not_contain_unknown(
        self,
        forge: ForgerOf[Object],
        repository: Subject,
    ) -> None:
        assert forge.entity() not in repository

    def test_should_contain_existing(
        self, forge: ForgerOf[Object], repository: Subject
    ) -> None:
        item = repository.create(forge.entity())

        assert item in repository

    def test_should_read_by_custom_field(
        self, forge: ForgerOf[Object], repository: Subject
    ) -> None:
        repository.with_key(AttributeKey("code"))

        item = repository.create(forge.entity())

        assert repository.read(item.code) == item

    def test_should_not_duplicate(
        self, forge: ForgerOf[Object], repository: Subject
    ) -> None:
        item = repository.create(forge.entity())

        duplicate = replace(forge.entity(), code=item.code)
        with pytest.raises(ExistsError) as cm:
            repository.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>"

    @pytest.mark.skip(reason="Removed intentionally")
    def test_should_not_not_duplicate_many_fields(
        self,
        forge: ForgerOf[Object],
        repository: Subject,
    ) -> None:
        item = repository.create(forge.entity())

        duplicate = replace(forge.entity(), name=item.name, code=item.code)
        with pytest.raises(ExistsError) as cm:
            repository.create(duplicate)

        assert cm.value.id == item.id
        assert str(cm.value) == f"code<{item.code}>,name<{item.name}>"

    def test_should_list(
        self,
        forge: ForgerOf[Object],
        repository: Subject,
    ) -> None:
        items = forge.collection()
        repository.with_seeded(*items)

        assert len(repository) == len(items)
        assert all(item in items for item in repository)

    def test_should_update(self, forge: ForgerOf[Object], repository: Subject) -> None:
        item = repository.create(forge.entity())
        updated = replace(forge.entity(), id=item.id)

        repository.update(updated)

        assert repository.read(item.id) == updated

    def test_should_not_delete_unknown(
        self,
        forge: ForgerOf[Object],
        repository: Subject,
    ) -> None:
        with pytest.raises(DoesNotExistError):
            repository.delete(forge.unknown_id())

    def test_should_delete(self, forge: ForgerOf[Object], repository: Subject) -> None:
        item = repository.create(forge.entity())

        repository.delete(item.id)

        with pytest.raises(DoesNotExistError):
            repository.read(item.id)
