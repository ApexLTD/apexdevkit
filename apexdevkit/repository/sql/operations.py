from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Self, Callable, Any

if TYPE_CHECKING:
    from collections.abc import Iterable


@dataclass(frozen=True, kw_only=True)
class SqlOperation(ABC):
    operands: list[str] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.operands)

    def add(self, operand: str | SqlOperation) -> Self:
        if isinstance(operand, type(self)):
            return self.add_many(operand.operands)

        compiled = str(operand)

        if compiled:
            self.operands.append(compiled)

        return self

    def add_many(self, operands: Iterable[str | SqlOperation]) -> Self:
        for operand in operands:
            self.add(operand)

        return self

    def __str__(self) -> str:
        return self.compile()

    @abstractmethod
    def compile(self) -> str:
        pass


@dataclass(frozen=True)
class SqlOr(SqlOperation):
    def compile(self) -> str:
        match len(self.operands):
            case 0:
                return ""
            case 1:
                return self.operands[0]
            case _:
                return "(" + " OR ".join(self.operands) + ")"


@dataclass(frozen=True)
class SqlAnd(SqlOperation):
    def compile(self) -> str:
        match len(self.operands):
            case 0:
                return ""
            case 1:
                return self.operands[0]
            case _:
                return "(" + " AND ".join(self.operands) + ")"


@dataclass(frozen=True)
class SqlColumnSet(SqlOperation):
    formatter: Callable[[Iterable[Any]], str] = ", ".join

    def vertical(self) -> Self:
        return replace(self, formatter=lambda o: "\t" + ",\n\t".join(o))

    def horizontal(self) -> Self:
        return replace(self, formatter=lambda o: ", ".join(o))

    def compile(self) -> str:
        return self.formatter(self.operands)
