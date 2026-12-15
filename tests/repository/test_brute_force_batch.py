from dataclasses import replace

from apexdevkit.repository import BruteForceBatch, InMemoryRepository
from tests.entities import Apple
from tests.forge import Forge


def test_should_load_missing(forge: Forge) -> None:
    target = forge.apple().collection()
    new = forge.apple().collection()
    storage = InMemoryRepository[Apple]().with_seeded(*target)
    batch = BruteForceBatch[Apple](inner=storage)

    loaded = batch.load(source=new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(item) for item in target + new]


def test_should_not_load_existing(forge: Forge) -> None:
    target = forge.apple().collection()
    new = forge.apple().collection()
    storage = InMemoryRepository[Apple]().with_seeded(*target)
    batch = BruteForceBatch[Apple](inner=storage)

    loaded = batch.load(source=target + new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(apple) for apple in target + new]


def test_should_prune_existing(forge: Forge) -> None:
    current = forge.apple().collection()
    *remaining, removed = current
    storage = InMemoryRepository[Apple]().with_seeded(*current)
    batch = BruteForceBatch[Apple](inner=storage)

    pruned = batch.prune(source=[removed])

    assert list(pruned) == [replace(removed)]
    assert list(batch) == [replace(item) for item in remaining]


def test_should_not_prune_missing(forge: Forge) -> None:
    current = forge.apple().collection()
    missing = forge.apple().collection()
    storage = InMemoryRepository[Apple]().with_seeded(*current)
    batch = BruteForceBatch[Apple](inner=storage)

    pruned = batch.prune(source=missing)

    assert list(pruned) == []
    assert list(batch) == [replace(item) for item in current]


def test_should_renew_existing(forge: Forge) -> None:
    current = forge.apple().collection()
    updated = [replace(forge.apple().entity(), id=item.id) for item in current]
    storage = InMemoryRepository[Apple]().with_seeded(*current)
    batch = BruteForceBatch[Apple](inner=storage)

    renewed = batch.renew(source=updated)

    assert list(renewed) == updated
    assert list(batch) == [replace(item) for item in updated]


def test_should_not_renew_missing(forge: Forge) -> None:
    current = forge.apple().collection()
    updated = forge.apple().collection()
    storage = InMemoryRepository[Apple]().with_seeded(*current)
    batch = BruteForceBatch[Apple](inner=storage)

    renewed = batch.renew(source=updated)

    assert list(renewed) == []
    assert list(batch) == [replace(item) for item in current]
