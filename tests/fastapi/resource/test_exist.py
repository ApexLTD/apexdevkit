import pytest
from fastapi.testclient import TestClient
from pypebbles.http import Httpx

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler.cli import setup_failing
from tests.forge import Forge


@pytest.fixture
def transport() -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup_failing(),
                base_url="http://testserver/exists/apples",
            )
        ),
    )


def test_should_not_create_existing(forge: Forge, transport: RestTransport) -> None:
    (
        RestRequest()
        .with_data(forge.apple().json())
        .using(transport)
        .create()
        .ensure(http_code=409)
        .and_api_fail()
        .with_code(409)
        .and_message("An item<Apple> with the  already exists.")
    )
