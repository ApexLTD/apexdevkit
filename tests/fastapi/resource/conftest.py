import pytest
from fastapi.testclient import TestClient
from pypebbles.http.drivers import Httpx

from apexdevkit.fastapi import RestfulResource
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.service import RestfulService
from apexdevkit.testing import RestTransport
from tests.appler import Apple
from tests.appler.cli import setup
from tests.appler.core.success import SuccessfulService
from tests.appler.sample_api import AppleFormatter
from tests.fastapi.fake import FakeApple


@pytest.fixture
def transport(service: RestfulService[Apple]) -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup(
                    DependableBuilder.from_builder(
                        RestfulResource.PreBuilt(
                            instance=service,
                            formatter=AppleFormatter(),
                        )
                    )
                ),
                base_url="http://testserver/apples",
            )
        ),
    )


@pytest.fixture
def apple() -> FakeApple:
    return FakeApple()


@pytest.fixture
def service(apple: FakeApple) -> SuccessfulService:
    return SuccessfulService(always_return=apple.entity())
