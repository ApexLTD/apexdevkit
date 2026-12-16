from __future__ import annotations

from pypebbles import JsonDict

from apexdevkit.fastapi import (
    FastApiBuilder,
    RestfulRepository,
    RestfulResource,
    RestfulRouter,
)
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.schema import SchemaFields
from apexdevkit.repository import InMemoryRepository
from tests.readme_examples.entity import Book


class BookFields(SchemaFields):
    def readable(self) -> JsonDict:
        return JsonDict().with_a(id=str).and_a(title=str).and_a(pages=int)


dependency = DependableBuilder.from_builder(
    RestfulResource.PreBuilt(
        instance=RestfulRepository(InMemoryRepository[Book]()),
        formatter=Book.formatter(),
    )
)

app = (
    FastApiBuilder()
    .with_title("Library")
    .with_route(
        books=RestfulRouter.named("book")
        .with_fields(BookFields())
        .with_default_dependency(dependency)
        .routes()
        .default()
        .build()
    )
    .build()
)
