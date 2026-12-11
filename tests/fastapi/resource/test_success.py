from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import ANY
from uuid import uuid4

import pytest

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.testing import RestRequest, RestTransport

if TYPE_CHECKING:
    from tests.appler.core.success import SuccessfulService
    from tests.fastapi.fake import FakeApple


def test_should_create(
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
    (
        RestRequest()
        .with_data(apple.json())
        .using(transport)
        .create()
        .ensure(http_code=201)
        .and_api_success()
        .with_code(201)
        .and_item(apple.json().with_a(id=ANY))
    )


def test_should_read_one(
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
    (
        RestRequest()
        .item(with_id=apple.entity().id)
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_item(apple.json().with_a(id=ANY))
    )


@pytest.mark.skip("Broken, needs override for RestfulRepository.read_many")
def test_should_read_many(
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
    (
        RestRequest()
        .with_params(color="red")
        .using(transport)
        .read()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
        .and_collection([apple.json().with_a(id=ANY)])
    )


def test_should_read_all(
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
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
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
    (
        RestRequest()
        .item(with_id=apple.entity().id)
        .with_data(apple.json())
        .using(transport)
        .update()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_replace_one(
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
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
    transport: RestTransport,
    apple: FakeApple,
    service: SuccessfulService,
) -> None:
    (
        RestRequest()
        .item(with_id=apple.entity().id)
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )


def test_should_sub_resource(apple: FakeApple, transport: RestTransport) -> None:
    (
        RestRequest()
        .item(with_id=apple.entity().id)
        .sub_resource(name=RestfulName("price"))
        .item(with_id=apple.entity().id)
        .using(transport)
        .delete()
        .ensure(http_code=200)
        .and_api_success()
        .with_code(200)
    )
