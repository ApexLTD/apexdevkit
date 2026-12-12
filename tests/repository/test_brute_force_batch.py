from dataclasses import replace

from apexdevkit.repository import BruteForceBatch, InMemoryRepository
from tests.entities import Animal
from tests.forge import Forge


def test_should_load_missing(forge: Forge) -> None:
    target = forge.animal().collection()
    new = forge.animal().collection()
    storage = InMemoryRepository[Animal]().with_seeded(*target)
    batch = BruteForceBatch[Animal](inner=storage)

    loaded = batch.load(source=new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(item) for item in target + new]


def test_should_not_load_existing(forge: Forge) -> None:
    target = forge.animal().collection()
    new = forge.animal().collection()
    storage = InMemoryRepository[Animal]().with_seeded(*target)
    batch = BruteForceBatch[Animal](inner=storage)

    loaded = batch.load(source=target + new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(apple) for apple in target + new]


def test_should_prune_existing(forge: Forge) -> None:
    current = forge.animal().collection()
    *remaining, removed = current
    storage = InMemoryRepository[Animal]().with_seeded(*current)
    batch = BruteForceBatch[Animal](inner=storage)

    pruned = batch.prune(source=[removed])

    assert list(pruned) == [replace(removed)]
    assert list(batch) == [replace(item) for item in remaining]


def test_should_not_prune_missing(forge: Forge) -> None:
    current = forge.animal().collection()
    missing = forge.animal().collection()
    storage = InMemoryRepository[Animal]().with_seeded(*current)
    batch = BruteForceBatch[Animal](inner=storage)

    pruned = batch.prune(source=missing)

    assert list(pruned) == []
    assert list(batch) == [replace(item) for item in current]
