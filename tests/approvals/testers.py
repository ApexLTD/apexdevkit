from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository import DatabaseCommand
from apexdevkit.repository.sql import SqlTable

DBCommandVerifier = Callable[[DatabaseCommand], None]


@dataclass(frozen=True)
class Probe[T]:
    item: T

    def with_a(self, fn: Callable[[T], None]) -> None:
        fn(self.item)


@dataclass(frozen=True)
class SqlTableProbe:
    table: SqlTable[Any]
    item: Any

    def item_id(self) -> str:
        return getattr(self.item, "id", str(uuid4()))

    def count_all(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.count_all())

    def insert(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.insert(self.item))

    def select(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.select(self.item_id()))

    def select_all(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.select_all())

    def update(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.update(self.item))

    def delete(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.delete(self.item_id()))

    def delete_all(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.delete_all())

    def select_duplicate(self) -> Probe[DatabaseCommand]:
        return Probe(self.table.select_duplicate(self.item))


class SqlTableTester[T](ABC):
    def test_should_count(self, verify: DBCommandVerifier) -> None:
        self.probe.count_all().with_a(verify)

    def test_should_insert(self, verify: DBCommandVerifier) -> None:
        self.probe.insert().with_a(verify)

    def test_should_select(self, verify: DBCommandVerifier) -> None:
        self.probe.select().with_a(verify)

    def test_should_select_all(self, verify: DBCommandVerifier) -> None:
        self.probe.select_all().with_a(verify)

    def test_should_update(self, verify: DBCommandVerifier) -> None:
        self.probe.update().with_a(verify)

    def test_should_delete(self, verify: DBCommandVerifier) -> None:
        self.probe.delete().with_a(verify)

    def test_should_delete_all(self, verify: DBCommandVerifier) -> None:
        self.probe.delete_all().with_a(verify)

    def test_should_select_duplicate(self, verify: DBCommandVerifier) -> None:
        self.probe.select_duplicate().with_a(verify)

    @pytest.fixture
    def verify(self, approve: ApprovalCase) -> DBCommandVerifier:
        def _(command: DatabaseCommand) -> None:
            approve.sql().compact(command.sql)
            approve.json().mapping(command.payload)  # type: ignore[arg-type]

        return _

    @property
    def probe(self) -> SqlTableProbe:
        return SqlTableProbe(self.table(), self.item())

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError
