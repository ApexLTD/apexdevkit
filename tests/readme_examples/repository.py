from __future__ import annotations

from apexdevkit.repository import Database, DatabaseCommand
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import (
    AutoSqliteTable,
    SqliteFileConnector,
    SqliteRepository,
)
from tests.readme_examples.entity import Book

db = Database(SqliteFileConnector("books.db"))
db.execute(
    DatabaseCommand(
        "CREATE TABLE IF NOT EXISTS book "
        "(id TEXT PRIMARY KEY, title TEXT NOT NULL, pages INT NOT NULL)"
    )
).fetch_none()

books = SqliteRepository[Book](
    db=db,
    table=AutoSqliteTable()
    .with_name("book")
    .and_a(SqlField("id").as_id())
    .and_a(SqlField("title"))
    .and_a(SqlField("pages"))
    .build(with_a=Book.formatter()),
)

book = books.create(Book(title="Dune", pages=412))
books.read(book.id)
