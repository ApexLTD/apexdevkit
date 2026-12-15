from __future__ import annotations

from dataclasses import replace
from unittest.mock import ANY

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.repository import Repository
from apexdevkit.testing import RestRequest, RestTransport
from tests.entities import Apple, Color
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


def test_should_read_one(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    storage.create(apple.entity())

    (
        RestRequest()
        .item(with_id=apple.json()["id"])
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_item(apple.json().with_a(id=ANY))
    )


def test_should_read_many(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    storage.create(apple.entity())
    storage.create(replace(forge.apple().entity(), color=Color.gold))

    (
        RestRequest()
        .with_params(color=apple.json()["color"])
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_collection([apple.json().with_a(id=ANY)])
    )


def test_should_read_all(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    storage.create(apple.entity())

    (
        RestRequest()
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_collection([apple.json().with_a(id=ANY)])
    )


def test_should_update_one(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    apple_id = storage.create(apple.entity()).id

    (
        RestRequest()
        .item(with_id=apple_id)
        .with_data(apple.json())
        .using(transport)
        .update()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_replace_one(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    storage.create(apple.entity())

    (
        RestRequest()
        .with_data(apple.json())
        .using(transport)
        .replace()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_delete_one(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    apple_id = storage.create(apple.entity()).id

    (
        RestRequest()
        .item(with_id=apple_id)
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_sub_resource(
    forge: Forge,
    storage: Repository[Apple],
    transport: RestTransport,
) -> None:
    apple = forge.apple().cached()
    apple_id = storage.create(apple.entity()).id

    (
        RestRequest()
        .item(with_id=apple_id)
        .sub_resource(name=RestfulName("price"))
        .item(with_id=apple_id)
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )
