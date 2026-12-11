from typing import Any

import pytest

from apexdevkit.error import ExistsError
from apexdevkit.fastapi.service import RestfulService
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler.core.failure import FailingService
from tests.fastapi.fake import FakeApple


@pytest.fixture
def service() -> RestfulService[Any]:
    return FailingService(ExistsError)


def test_should_not_create_existing(transport: RestTransport) -> None:
    (
        RestRequest()
        .with_data(FakeApple().json())
        .using(transport)
        .create()
        .ensure(http_code=409)
        .and_api_fail()
        .with_code(409)
        .and_message("An item<Apple> with the  already exists.")
    )
