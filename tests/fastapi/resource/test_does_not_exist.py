from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pypebbles.http import Httpx

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler.cli import setup_failing
from tests.forgers import AppleForger


@pytest.fixture
def transport() -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup_failing(),
                base_url="http://testserver/not-found/apples",
            )
        ),
    )


def test_should_not_read_unknown(transport: RestTransport) -> None:
    (
        RestRequest()
        .item(with_id=uuid4())
        .using(transport)
        .read()
        .ensure(http_code=404)
        .and_api_fail()
        .with_code(404)
        .and_message("An item<Apple> with id<unknown> does not exist.")
    )


def test_should_not_update_unknown(transport: RestTransport) -> None:
    apple = AppleForger().json()

    (
        RestRequest()
        .item(with_id=apple["id"])
        .with_data(apple)
        .using(transport)
        .update()
        .ensure(http_code=404)
        .and_api_fail()
        .with_code(404)
        .and_message("An item<Apple> with id<unknown> does not exist.")
    )


def test_should_not_replace_unknown(transport: RestTransport) -> None:
    apple = AppleForger().json()

    (
        RestRequest()
        .with_data(apple)
        .using(transport)
        .replace()
        .ensure(http_code=404)
        .and_api_fail()
        .with_code(404)
        .and_message("An item<Apple> with id<unknown> does not exist.")
    )


def test_should_not_delete_unknown(transport: RestTransport) -> None:
    apple = AppleForger().json()

    (
        RestRequest()
        .item(with_id=apple["id"])
        .using(transport)
        .delete()
        .ensure(http_code=404)
        .and_api_fail()
        .with_code(404)
        .and_message("An item<Apple> with id<unknown> does not exist.")
    )
