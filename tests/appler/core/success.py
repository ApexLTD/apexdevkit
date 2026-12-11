from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from unittest.mock import MagicMock

from apexdevkit.fastapi import RestfulService
from tests.appler import Apple

if TYPE_CHECKING:
    from collections.abc import Iterable

    from pypebbles import JsonDict


@dataclass(frozen=True)
class SuccessfulService(RestfulService[Apple]):
    always_return: Apple

    log: MagicMock = field(default_factory=MagicMock)

    def create_one(self, item: Apple) -> Apple:
        self.log(create_one=item)

        return self.always_return

    def read_one(self, with_id: str) -> Apple:
        self.log(read_one=with_id)

        return self.always_return

    def read_many(self, query: JsonDict) -> Iterable[Apple]:
        self.log(read_many=query)

        return [self.always_return]

    def read_all(self) -> Iterable[Apple]:
        self.log(read_all=None)

        return [self.always_return]

    def update_one(self, item: Apple) -> Apple:
        self.log(update_one=item)

        return self.always_return

    def replace_one(self, item: Apple) -> Apple:
        self.log(replace_one=item)

        return self.always_return

    def delete_one(self, with_id: str) -> Apple:
        self.log(delete_one=with_id)

        return self.always_return
