from __future__ import annotations

from unittest.mock import ANY

import pytest
from pypebbles import JsonDict

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport
from tests.forge import Forge


def test_should_create(forge: Forge, transport: RestTransport) -> None:
    apple = forge.apple().json()

    (
        RestRequest()
        .with_data(apple)
        .using(transport)
        .create()
        .ensure(http_code=201)
        .and_api_success()
        .with_code(201)
        .and_item(apple.with_a(id=ANY))
    )


def test_should_read_one(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .item(with_id=apple["id"])
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_item(apple.with_a(id=ANY))
    )


@pytest.mark.skip("Broken, needs override for RestfulRepository.read_many")
def test_should_read_many(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .with_params(color="red")
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_collection([apple.with_a(id=ANY)])
    )


def test_should_read_all(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_collection([apple.with_a(id=ANY)])
    )


def test_should_update_one(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .item(with_id=apple["id"])
        .with_data(apple)
        .using(transport)
        .update()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_replace_one(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .with_data(apple)
        .using(transport)
        .replace()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_delete_one(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .item(with_id=apple["id"])
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_sub_resource(transport: RestTransport, apple: JsonDict) -> None:
    (
        RestRequest()
        .item(with_id=apple["id"])
        .sub_resource(name=RestfulName("price"))
        .item(with_id=apple["id"])
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )
