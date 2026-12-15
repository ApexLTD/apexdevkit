from __future__ import annotations

from apexdevkit.repository import MsSqlRepository
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField
from tests.readme_examples.entity import Book

books = MsSqlRepository[Book](
    table=AutoMsSqlTable()
    .with_schema("library")
    .with_table("book")
    .and_a(SqlField("id").as_id())
    .and_a(SqlField("title"))
    .and_a(SqlField("pages"))
    .build(with_a=Book.formatter()),
)

book = books.create(Book(title="Dune", pages=412))
books.read(book.id)
