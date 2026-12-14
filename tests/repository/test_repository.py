from collections.abc import Iterable
from pathlib import Path

import pytest

from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository import (
    Database,
    DatabaseCommand,
    InMemoryRepository,
    Repository,
    SqliteRepository,
)
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import AutoSqliteTable, SqliteFileConnector
from tests.entities import Animal, Apple
from tests.forge import Forge
from tests.forgers import ForgerOf
from tests.repository.tester import RepositoryTester


class TestInMemory(RepositoryTester[Apple]):
    def forge(self) -> ForgerOf[Apple]:
        return Forge().apple()

    def repository(self) -> InMemoryRepository[Apple]:
        return InMemoryRepository[Apple]().with_key(function=AttributeKey("code"))


class TestSqlite(RepositoryTester[Animal]):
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
                .build(with_a=Animal.formatter())
            ),
        )

    def table(self) -> str:
        return f"{self.__class__.__name__}_ITEM"

    def db(self) -> Database:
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
