import pytest
from fastapi.testclient import TestClient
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


@pytest.fixture
def service(storage: Repository[Apple]) -> RestfulService[Apple]:
    return RestfulRepository(repository=storage)


@pytest.fixture
def storage() -> Repository[Apple]:
    return InMemoryRepository[Apple]()
