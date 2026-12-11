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
from tests.appler.core.success import SuccessfulService
from tests.fastapi.fake import FakeApple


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
def apple() -> FakeApple:
    return FakeApple()


@pytest.fixture
def service(apple: FakeApple) -> SuccessfulService:
    return RestfulRepository(
        repository=InMemoryRepository[Apple]().with_seeded(apple.entity())
    )
