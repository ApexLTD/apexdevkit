from unittest.mock import MagicMock

import pytest
from pymssql.exceptions import DatabaseError

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.repository import Database, MsSqlRepository
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField
from tests.entities import Animal
from tests.forge import Forge

TABLE = (
    AutoMsSqlTable()
    .with_schema("test")
    .with_table("animals")
    .with_a(sql_field=SqlField("id").as_id())
    .with_a(sql_field=SqlField("name"))
    .with_a(sql_field=SqlField("age"))
    .build(with_a=Animal.formatter())
)


def test_should_retrieve_all(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_all.return_value = [animal.json()]
    result = list(iter(MsSqlRepository[Animal](db=db, table=TABLE)))

    db.execute.assert_called_once_with(TABLE.select_all())
    executor.fetch_all.assert_called_once()
    assert result == [animal.entity()]


def test_should_count_all() -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = {"n_items": 1}
    result = len(MsSqlRepository[Animal](db=db, table=TABLE))

    db.execute.assert_called_once_with(TABLE.count_all())
    executor.fetch_one.assert_called_once()
    assert result == 1


def test_should_delete(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    MsSqlRepository[Animal](db=db, table=TABLE).delete(animal.id)

    db.execute.assert_called_once_with(TABLE.delete(animal.id))
    executor.fetch_none.assert_called_once()


def test_should_delete_all() -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    MsSqlRepository[Animal](db=db, table=TABLE).delete_all()

    db.execute.assert_called_once_with(TABLE.delete_all())
    executor.fetch_none.assert_called_once()


def test_should_create(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = animal.json()

    result = MsSqlRepository[Animal](db=db, table=TABLE).create(animal.entity())

    db.execute.assert_called_once_with(TABLE.insert(animal.entity()))
    executor.fetch_one.assert_called_once()
    assert result == animal.entity()


def test_should_not_duplicate(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = DatabaseError(2627, b"duplication")

    with pytest.raises(ExistsError):
        MsSqlRepository[Animal](db=db, table=TABLE).create(animal)


def test_should_not_create(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = DatabaseError(0, b"error")

    with pytest.raises(DatabaseError):
        MsSqlRepository[Animal](db=db, table=TABLE).create(animal)


def test_should_read(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = animal.json()

    result = MsSqlRepository[Animal](db=db, table=TABLE).read(animal.id)

    db.execute.assert_called_once_with(TABLE.select(animal.id))
    executor.fetch_one.assert_called_once()
    assert result == animal.entity()


def test_should_not_read_unknown(forge: Forge) -> None:
    animal = forge.animal().cached()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = None

    with pytest.raises(DoesNotExistError):
        MsSqlRepository[Animal](db=db, table=TABLE).read(animal.id)


def test_should_update(forge: Forge) -> None:
    animal = forge.animal().cached().entity()
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    MsSqlRepository[Animal](db=db, table=TABLE).update(animal)

    db.execute.assert_called_once_with(TABLE.update(animal))
    executor.fetch_none.assert_called_once()
