from dataclasses import replace
from pathlib import Path
from uuid import uuid4

import pytest

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.repository import Database, DatabaseCommand
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import AutoSqliteTable, SqliteRepository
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
            id     TEXT NOT NULL PRIMARY KEY,
            name   TEXT NOT NULL,
            age    INT  NOT NULL,
            parent INT  NOT NULL,
            fixed  INT  NOT NULL,

            UNIQUE (id)
        );
        """
    )


@pytest.fixture
def item(forge: Forge) -> Object:
    return replace(forge.animal().entity(), parent=0)


@pytest.fixture
def repository(sqlite_db: Database) -> Subject:
    sqlite_db.execute(setup()).fetch_none()

    return Subject(
        db=sqlite_db,
        table=(
            AutoSqliteTable()
            .with_name(TABLE)
            .and_a(SqlField("id").as_id().composite())
            .and_a(SqlField("name").selectable())
            .and_a(SqlField("age"))
            .and_a(SqlField("parent").parent(value=0))
            .and_a(SqlField("fixed").fixed(value=1))
            .build(with_a=Object.formatter())
        ),
    )


def test_should_not_build_without_target() -> None:
    builder = AutoSqliteTable()

    with pytest.raises(ValueError, match=r"Cannot build sql table."):
        builder.build(with_a=Object.formatter())


def test_should_list_nothing_when_empty(repository: Subject) -> None:
    assert len(repository) == 0
    assert list(repository) == []


def test_should_not_read_unknown(repository: Subject) -> None:
    with pytest.raises(DoesNotExistError):
        repository.read(str(uuid4()))


def test_should_create(repository: Subject, item: Object) -> None:
    assert repository.create(item) == replace(item)


def test_should_not_duplicate_on_create(repository: Subject, item: Object) -> None:
    repository.create(item)

    with pytest.raises(ExistsError, match=f"id<{item.id}>"):
        repository.create(item)


def test_should_persist(repository: Subject, item: Object) -> None:
    repository.create(item)

    assert len(repository) == 1
    assert repository.read(item.name) == replace(item)


def test_should_persist_update(repository: Subject, item: Object) -> None:
    old_item = Object(id=item.id, name="new", age=0)
    repository.create(old_item)

    repository.update(item)

    assert repository.read(item.name) == replace(item)


def test_should_persist_delete(repository: Subject, item: Object) -> None:
    repository.create(item)

    repository.delete(item.name)

    assert list(repository) == []


def test_should_persist_delete_all(repository: Subject, item: Object) -> None:
    repository.create(item)

    repository.delete_all()

    assert list(repository) == []
