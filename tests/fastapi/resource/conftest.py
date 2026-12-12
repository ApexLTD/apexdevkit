import pytest
from fastapi.testclient import TestClient
from pypebbles.http.drivers import Httpx

from apexdevkit.fastapi import RestfulRepository
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.service import RestfulService
from apexdevkit.repository import InMemoryRepository
from apexdevkit.testing import RestTransport
from tests.appler import Apple
from tests.appler.cli import setup
from tests.forge import Forge
from tests.forgers import AppleForger, ForgerOf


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
def apple(forge: Forge) -> ForgerOf[Apple]:
    return forge.apple().cached()


@pytest.fixture
def service(apple: AppleForger) -> RestfulService[Apple]:
    return RestfulRepository(
        repository=InMemoryRepository[Apple]().with_seeded(apple.entity())
    )
