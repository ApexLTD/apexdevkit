from dataclasses import replace
from pathlib import Path

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.repository import Database, DatabaseCommand, SqliteRepository
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import AutoSqliteTable
from tests.entities import Animal
from tests.forge import Forge

Object = Animal
Subject = SqliteRepository[Animal]

TABLE = f"{Path(__file__).stem}_ITEM"


def setup() -> DatabaseCommand:
    return DatabaseCommand(
        f"""
        CREATE TABLE IF NOT EXISTS {TABLE}
        (
            id    TEXT NOT NULL PRIMARY KEY,
            name  TEXT NOT NULL,
            age   INTEGER NOT NULL,
            parent INTEGER NOT NULL,

            UNIQUE (id)
        );
        """,
    )


@pytest.fixture
def repository(sqlite_db: Database) -> Subject:
    sqlite_db.execute(setup()).fetch_none()

    return SqliteRepository(
        db=sqlite_db,
        table=(
            AutoSqliteTable()
            .with_name(TABLE)
            .with_a(SqlField("id").as_id())
            .and_a(SqlField("name"))
            .and_a(SqlField("age"))
            .and_a(SqlField("parent"))
            .build(with_a=Object.formatter())
        ),
    )


def test_should_list_nothing_when_empty(repository: Subject) -> None:
    assert len(repository) == 0
    assert list(repository) == []


def test_should_not_read_unknown(forge: Forge, repository: Subject) -> None:
    unknown_id = forge.animal().unknown_id()

    with pytest.raises(DoesNotExistError):
        repository.read(unknown_id)


def test_should_create(forge: Forge, repository: Subject) -> None:
    item = forge.animal().entity()

    assert repository.create(item) == replace(item)


def test_should_not_duplicate_on_create(forge: Forge, repository: Subject) -> None:
    item = forge.animal().entity()
    repository.create(item)

    with pytest.raises(ExistsError, match=f"id<{item.id}>") as cm:
        repository.create(item)

    assert cm.value.id == item.id


def test_should_persist(forge: Forge, repository: Subject) -> None:
    item = forge.animal().entity()
    repository.create(item)

    assert len(repository) == 1
    assert repository.read(item.id) == item
    assert list(repository) == [item]


def test_should_persist_update(forge: Forge, repository: Subject) -> None:
    old_item = forge.animal().entity()
    repository.create(old_item)

    item = replace(forge.animal().entity(), id=old_item.id)
    repository.update(item)

    assert repository.read(item.id) == item


def test_should_persist_delete(forge: Forge, repository: Subject) -> None:
    item = repository.create(forge.animal().entity())

    repository.delete(item.id)

    assert list(repository) == []
