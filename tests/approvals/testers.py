from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial
from typing import Any
from uuid import uuid4

import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository import DatabaseCommand
from apexdevkit.repository.sql import SqlTable

DBCommandVerifier = Callable[[DatabaseCommand], None]


class SqlTableTester[T](ABC):
    def test(self, verify: DBCommandVerifier) -> None:
        for name, probe in self.probe.items():
            probe.with_a(partial(verify, name))

    @pytest.fixture
    def verify(self, approve: ApprovalCase) -> DBCommandVerifier:
        def _(name: str, command: DatabaseCommand) -> None:
            approve.sub_case(name).sql().compact(command.sql)
            approve.sub_case(name).json().mapping(command.payload)  # type: ignore[arg-type]

        return _

    @property
    def probe(self) -> Mapping[str, Probe[DatabaseCommand]]:
        return SqlTableProbe(self.table(), self.item()).mapping()

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError


@dataclass(frozen=True)
class SqlTableProbe:
    table: SqlTable[Any]
    item: Any

    @property
    def item_id(self) -> str:
        return getattr(self.item, "id", str(uuid4()))

    def mapping(self) -> Mapping[str, Probe[DatabaseCommand]]:
        return {
            "count_all": Probe(self.table.count_all()),
            "insert": Probe(self.table.insert(self.item)),
            "select": Probe(self.table.select(self.item_id)),
            "select_all": Probe(self.table.select_all()),
            "update": Probe(self.table.update(self.item)),
            "delete": Probe(self.table.delete(self.item_id)),
            "delete_all": Probe(self.table.delete_all()),
            "select_duplicate": Probe(self.table.select_duplicate(self.item)),
        }


@dataclass(frozen=True)
class Probe[T]:
    item: T

    def with_a(self, fn: Callable[[T], None]) -> None:
        fn(self.item)
