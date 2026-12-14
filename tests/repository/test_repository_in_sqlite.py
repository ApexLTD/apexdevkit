from collections.abc import Iterable
from pathlib import Path

import pytest

from apexdevkit.error import ExistsError
from apexdevkit.repository import (
    Database,
    DatabaseCommand,
    Repository,
    SqliteRepository,
)
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import AutoSqliteTable, SqliteFileConnector
from tests.entities import Animal
from tests.forge import Forge
from tests.forgers import ForgerOf
from tests.repository.tester import RepositoryTester

Object = Animal
Subject = SqliteRepository[Animal]


class TestRepositoryInSqlite(RepositoryTester[Animal]):
    def test_should_not_duplicate(self) -> None:
        item = self.subject.create(self.forge().entity())

        with pytest.raises(ExistsError, match=f"id<{item.id}>") as cm:
            self.subject.create(item)

        assert cm.value.id == item.id

    def repository(self) -> Repository[Animal]:
        return SqliteRepository(
            db=self.db(),
            table=(
                AutoSqliteTable()
                .with_name(self.table())
                .with_a(SqlField("id").as_id())
                .and_a(SqlField("name"))
                .and_a(SqlField("age"))
                .and_a(SqlField("parent"))
                .build(with_a=Object.formatter())
            ),
        )

    def table(self) -> str:
        return f"{self.__class__.__name__}_ITEM"

    def db(self):
        return Database(SqliteFileConnector("test.db"))

    def forge(self) -> ForgerOf[Animal]:
        return Forge().animal()

    @pytest.fixture(autouse=True)
    def managed_db(self) -> Iterable[None]:
        self.setup()

        try:
            yield
        finally:
            Path("test.db").unlink(missing_ok=True)

    def setup(self) -> None:
        self.db().execute(
            DatabaseCommand(
                f"""
                CREATE TABLE IF NOT EXISTS {self.table()}
                (
                    id    TEXT NOT NULL PRIMARY KEY,
                    name  TEXT NOT NULL,
                    age   INTEGER NOT NULL,
                    parent INTEGER NOT NULL,

                    UNIQUE (id)
                );
                """,
            )
        ).fetch_none()
