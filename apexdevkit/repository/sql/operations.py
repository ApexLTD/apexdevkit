from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable


@dataclass(frozen=True, kw_only=True)
class SqlOperation:
    """SQL operands joined by a formatter, such as AND, OR or a column list.

    `compile` gives an empty string for no operands, the operand itself for one, and a
    parenthesized join for several. Adding an operation of the same type flattens it.
    """

    formatter: Callable[[Iterable[Any]], str]

    operands: list[str] = field(default_factory=list)

    def add(self, operand: str | SqlOperation) -> Self:
        if isinstance(operand, type(self)):
            return self.add_many(operand.operands)

        self.operands.append(str(operand))

        return self

    def add_many(self, operands: Iterable[str | SqlOperation]) -> Self:
        for operand in operands:
            self.add(operand)

        return self

    def __str__(self) -> str:
        return self.compile()

    def compile(self) -> str:
        match len(self.operands):
            case 0:
                return ""
            case 1:
                return self.operands[0]
            case _:
                return "(" + self.formatter(self.operands) + ")"


@dataclass(frozen=True)
class SqlOr(SqlOperation):
    """Operands joined with OR."""

    formatter: Callable[[Iterable[Any]], str] = " OR ".join


@dataclass(frozen=True)
class SqlAnd(SqlOperation):
    """Operands joined with AND."""

    formatter: Callable[[Iterable[Any]], str] = " AND ".join


@dataclass(frozen=True)
class SqlColumnSet(SqlOperation):
    """Operands joined as a column list: one per line (`vertical`) or inline."""

    formatter: Callable[[Iterable[Any]], str] = ", ".join

    def vertical(self) -> Self:
        return replace(self, formatter=lambda o: "\t" + ",\n\t".join(o))

    def horizontal(self) -> Self:
        return replace(self, formatter=", ".join)

    def compile(self) -> str:
        return self.formatter(self.operands)
