from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class PreSetFormatter:
    dumped: Mapping[str, Any] = field(default_factory=dict)
    loaded: Any = None

    def load(self, source: Mapping[str, Any]) -> Any:
        _ = source

        return self.loaded

    def dump(self, target: Any) -> Mapping[str, Any]:
        _ = target

        return self.dumped
