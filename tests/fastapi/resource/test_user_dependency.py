from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pypebbles.http import Httpx

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler.cli import setup
from tests.forgers import AppleForger


@pytest.fixture
def transport() -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                app=setup(),
                base_url="http://testserver/apples",
                headers={"Authorization": "Bearer 1234567890=="},
            )
        ),
    )


def test_should_persist_user_for_create_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().with_data(AppleForger().json()).using(transport).create()


def test_should_persist_user_for_read_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().item(with_id=AppleForger().json().get("id")).using(
            transport
        ).read()


def test_should_persist_user_for_read_all(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().using(transport).read()


def test_should_persist_user_for_update_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        (
            RestRequest()
            .item(with_id=AppleForger().json().get("id"))
            .with_data(AppleForger().json().drop("id").drop("color"))
            .using(transport)
            .update()
        )


def test_should_persist_user_for_replace_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().with_data(AppleForger().json()).using(transport).replace()


def test_should_persist_user_for_delete_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        (
            RestRequest()
            .item(with_id=AppleForger().json().get("id"))
            .using(transport)
            .delete()
        )
