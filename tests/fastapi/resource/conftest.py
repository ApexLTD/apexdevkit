from collections.abc import Iterable
from dataclasses import dataclass

import pytest
from fastapi.testclient import TestClient
from pypebbles import JsonDict
from pypebbles.http.drivers import Httpx

from apexdevkit.fastapi import RestfulRepository
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.service import RestfulService
from apexdevkit.repository import InMemoryRepository, Repository
from apexdevkit.testing import RestTransport
from tests.appler.cli import setup
from tests.entities import Apple


@pytest.fixture
def transport(service: RestfulService[Apple]) -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup(service),
                base_url="http://testserver/apples",
            )
        ),
    )


@dataclass(frozen=True)
class AppleService(RestfulRepository[Apple]):
    def read_many(self, query: JsonDict) -> Iterable[Apple]:
        color = query.get("color")

        return [a for a in self.repository if color is None or a.color == color]


@pytest.fixture
def service(storage: Repository[Apple]) -> RestfulService[Apple]:
    return AppleService(repository=storage)


@pytest.fixture
def storage() -> Repository[Apple]:
    return InMemoryRepository[Apple]()
