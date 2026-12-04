from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pypebbles import Environment

from apexdevkit.repository.core import ConnectionContextManager

if TYPE_CHECKING:
    from contextlib import AbstractContextManager

    from apexdevkit.repository import Connection


@dataclass(frozen=True)
class SqliteFileConnector:
    dsn: str = Environment().inject(variable="DSN")

    def connect(self) -> AbstractContextManager[Connection]:
        connection = sqlite3.connect(self.dsn, autocommit=True)
        connection.row_factory = sqlite3.Row

        return ConnectionContextManager(connection)
