from dataclasses import dataclass
from typing import Any

from .statements import SqlFieldManager
from .target import SqlTarget


@dataclass(frozen=True, kw_only=True)
class SqlTemplate:
    target: SqlTarget
    fields: SqlFieldManager

    @staticmethod
    def combine(*sql: Any) -> str:
        return "\n".join([str(line) for line in sql])
