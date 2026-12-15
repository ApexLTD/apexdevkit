from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable


@dataclass(frozen=True)
class SqlTarget:
    """The table a statement works on, plus the fixed opening lines of statements."""

    name: str

    def __str__(self) -> str:
        return self.name

    def count(self) -> Iterable[str]:
        yield "SELECT count(*) AS n_items"
        yield f"FROM {self.name}"

    def insert(self) -> Iterable[str]:
        yield "INSERT"
        yield f"INTO {self.name}"

    def select(self, columns: Any) -> Iterable[str]:
        yield "SELECT"
        yield str(columns)
        yield f"FROM {self.name}"

    def update(self) -> Iterable[str]:
        yield f"UPDATE {self.name}"
        yield "SET"

    def delete(self) -> Iterable[str]:
        yield "DELETE"
        yield f"FROM {self.name}"
