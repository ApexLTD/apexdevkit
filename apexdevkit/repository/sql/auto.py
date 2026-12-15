from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pypebbles import FluentDict

from apexdevkit.error import ExistsError
from apexdevkit.repository import DatabaseCommand

from .table import SqlTable

if TYPE_CHECKING:
    from collections.abc import Mapping

    from apexdevkit.formatter import Formatter

    from .field import SqlFieldSet
    from .template import SqlTemplate


@dataclass(frozen=True, kw_only=True)
class AutoSqlTable[T](SqlTable[T]):
    """SqlTable generated from field declarations.

    `templates` produce the SQL text, `fields` supply parameters for parent, fixed and
    filter values, and `formatter` converts between entities and rows. For commands that
    carry an item, the parameters are the dumped item merged with the fields'
    parameters, and the latter win on a clash.
    """

    fields: SqlFieldSet
    templates: SqlTemplate
    formatter: Formatter[Mapping[str, Any], T]

    def dump(self, item: T) -> FluentDict[Any]:
        return FluentDict(self.formatter.dump(item))

    def dump_id(self, item_id: str) -> FluentDict[str]:
        """Parameters for a lookup by id, keyed by the id field's name."""
        return FluentDict({self.fields.id_field.name: item_id})

    def count_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.count_all(),
            payload=self.fields.as_payload(),
        )

    def insert(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.insert(),
            payload=self.dump(item).merge(self.fields.as_payload()),
        )

    def select(self, item_id: str) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select(),
            payload=self.dump_id(item_id).merge(self.fields.as_payload()),
        )

    def select_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select_all(),
            payload=self.fields.as_payload(),
        )

    def select_duplicate(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select_duplicate(),
            payload=self.dump(item).merge(self.fields.as_payload()),
        )

    def update(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.update(),
            payload=self.dump(item).merge(self.fields.as_payload()),
        )

    def delete(self, item_id: str) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.delete(),
            payload=self.dump_id(item_id).merge(self.fields.as_payload()),
        )

    def delete_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.delete_all(),
            payload=self.fields.as_payload(),
        )

    def load(self, data: Mapping[str, Any]) -> T:
        return self.formatter.load(data)

    def exists(self, duplicate: T) -> ExistsError:
        """Describe a duplicate by its composite fields, such as `code<abc>,name<x>`."""
        return ExistsError(duplicate).with_duplicate(
            lambda _: ",".join(
                f"{key}<{value}>"
                for key, value in self.dump(duplicate)
                .select(*self.fields.composites())
                .items()
            )
        )
