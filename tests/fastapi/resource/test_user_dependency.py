from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pypebbles.http import Httpx

from apexdevkit.fastapi import RestfulResource, RestfulService
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler import Apple
from tests.appler.cli import setup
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
                headers={"Authorization": "Bearer 1234567890=="},
            )
        ),
    )


def test_should_persist_user_for_create_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().with_data(FakeApple().json()).using(transport).create()


def test_should_persist_user_for_read_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().item(with_id=FakeApple().json().get("id")).using(transport).read()


def test_should_persist_user_for_read_all(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().using(transport).read()


def test_should_persist_user_for_update_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        (
            RestRequest()
            .item(with_id=FakeApple().json().get("id"))
            .with_data(FakeApple().json().drop("id").drop("color"))
            .using(transport)
            .update()
        )


def test_should_persist_user_for_replace_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        RestRequest().with_data(FakeApple().json()).using(transport).replace()


def test_should_persist_user_for_delete_one(transport: RestTransport) -> None:
    with pytest.raises(ValueError, match="Unauthorized"):
        (
            RestRequest()
            .item(with_id=FakeApple().json().get("id"))
            .using(transport)
            .delete()
        )
