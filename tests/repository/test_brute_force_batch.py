from dataclasses import replace

from apexdevkit.repository import BruteForceBatch, InMemoryRepository
from tests.entities import Animal
from tests.forge import Forge


def test_should_load_missing(forge: Forge) -> None:
    target = forge.animal().collection(of_the_size=1)
    new = forge.animal().collection(of_the_size=2)
    storage = InMemoryRepository[Animal]().with_seeded(*target)
    batch = BruteForceBatch(inner=storage)

    loaded = batch.load(source=new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(item) for item in target + new]


def test_should_not_load_existing(forge: Forge) -> None:
    target = forge.animal().collection(of_the_size=1)
    new = forge.animal().collection(of_the_size=2)
    storage = InMemoryRepository[Animal]().with_seeded(*target)
    batch = BruteForceBatch(inner=storage)

    loaded = batch.load(source=target + new)

    assert list(loaded) == [replace(item) for item in new]
    assert list(batch) == [replace(apple) for apple in target + new]


def test_should_prune_existing(forge: Forge) -> None:
    current = forge.animal().collection(of_the_size=3)
    *remaining, removed = current

    batch = BruteForceBatch(inner=InMemoryRepository[Animal]().with_seeded(*current))

    pruned = batch.prune(source=[removed])

    assert list(pruned) == [replace(removed)]
    assert list(batch) == [replace(item) for item in remaining]


def test_should_not_prune_missing(forge: Forge) -> None:
    current = forge.animal().collection(of_the_size=2)
    missing = forge.animal().collection(of_the_size=1)
    batch = BruteForceBatch(inner=InMemoryRepository[Animal]().with_seeded(*current))

    pruned = batch.prune(source=missing)

    assert list(pruned) == []
    assert list(batch) == [replace(item) for item in current]
