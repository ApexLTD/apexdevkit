import pytest
from faker import Faker
from fastapi.requests import Request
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
def transport(dependency: DependableBuilder) -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup(dependency),
                base_url="http://testserver/apples",
                headers={"Authorization": "Bearer YWRtaW46OQ=="},
            )
        ),
    )


def administrator(request: Request) -> None:
    token = request.headers.get("Authorization")

    if token == "Bearer YWRtaW46OQ==":
        return

    raise ValueError("Unauthorized")


@pytest.fixture
def dependency(builder: RestfulResource.Builder[Apple]) -> DependableBuilder:
    return DependableBuilder.from_builder(builder).with_user(administrator)


@pytest.fixture
def username(faker: Faker) -> str:
    return faker.word()


@pytest.fixture
def builder(service: RestfulService[Apple]) -> RestfulResource.Builder[Apple]:
    return RestfulResource.PreBuilt(instance=service, formatter=AppleFormatter())


@pytest.fixture
def apple() -> FakeApple:
    return FakeApple()


@pytest.fixture
def service(apple: FakeApple) -> SuccessfulService:
    return SuccessfulService(always_return=apple.entity())
