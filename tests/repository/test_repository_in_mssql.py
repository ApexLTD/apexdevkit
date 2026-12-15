from unittest.mock import MagicMock

import pytest
from pymssql.exceptions import DatabaseError, OperationalError

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.repository import Database, MsSqlRepository
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField
from tests.entities import Apple
from tests.forge import Forge
from tests.forgers import ForgerOf

Object = Apple
Subject = MsSqlRepository[Apple]

TABLE = (
    AutoMsSqlTable()
    .with_schema("test")
    .with_table("table")
    .with_a(sql_field=SqlField("id").as_id())
    .with_a(sql_field=SqlField("name"))
    .build(with_a=Object.formatter())
)


@pytest.fixture
def item(forge: Forge) -> ForgerOf[Object]:
    return forge.apple().cached()  # type: ignore[return-value]


def test_should_retrieve_all(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_all.return_value = [item.json()]
    result = list(iter(Subject(db=db, table=TABLE)))

    db.execute.assert_called_once_with(TABLE.select_all())
    executor.fetch_all.assert_called_once()
    assert result == [item.entity()]


def test_should_count_all() -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = {"n_items": 1}
    result = len(Subject(db=db, table=TABLE))

    db.execute.assert_called_once_with(TABLE.count_all())
    executor.fetch_one.assert_called_once()
    assert result == 1


def test_should_delete(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    Subject(db=db, table=TABLE).delete(item.entity().id)

    db.execute.assert_called_once_with(TABLE.delete(item.entity().id))
    executor.fetch_none.assert_called_once()


def test_should_delete_all() -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    Subject(db=db, table=TABLE).delete_all()

    db.execute.assert_called_once_with(TABLE.delete_all())
    executor.fetch_none.assert_called_once()


def test_should_create(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = item.json()

    result = Subject(db=db, table=TABLE).create(item.entity())

    db.execute.assert_called_once_with(TABLE.insert(item.entity()))
    executor.fetch_one.assert_called_once()
    assert result == item.entity()


def test_should_not_duplicate(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = DatabaseError(2627, b"duplication")

    with pytest.raises(ExistsError):
        Subject(db=db, table=TABLE).create(item.entity())


def test_should_not_create(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = DatabaseError(0, b"error")

    with pytest.raises(DatabaseError):
        Subject(db=db, table=TABLE).create(item.entity())


def test_should_read(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = item.json()

    result = Subject(db=db, table=TABLE).read(item.entity().id)

    db.execute.assert_called_once_with(TABLE.select(item.entity().id))
    executor.fetch_one.assert_called_once()
    assert result == item.entity()


def test_should_not_read_unknown(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    executor.fetch_one.return_value = None

    with pytest.raises(DoesNotExistError):
        Subject(db=db, table=TABLE).read(item.unknown_id())


def test_should_not_read_when_id_type_missmatch(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = OperationalError(0, b"Conversion failed")

    with pytest.raises(DoesNotExistError):
        Subject(db=db, table=TABLE).read(item.unknown_id())


def test_should_fail_to_read_when_operational_error(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    db.execute.side_effect = OperationalError(0, b"")

    with pytest.raises(OperationalError):
        Subject(db=db, table=TABLE).read(item.unknown_id())


def test_should_update(item: ForgerOf[Object]) -> None:
    db = MagicMock(spec=Database)
    executor = MagicMock()
    db.execute.return_value = executor

    Subject(db=db, table=TABLE).update(item.entity())

    db.execute.assert_called_once_with(TABLE.update(item.entity()))
    executor.fetch_none.assert_called_once()
