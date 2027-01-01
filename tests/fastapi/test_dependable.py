from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from threading import Barrier
from typing import Any, override
from unittest.mock import MagicMock

from faker import Faker
from fastapi import Request
from fastapi.testclient import TestClient
from pypebbles.http.drivers import Httpx

from apexdevkit.error import DoesNotExistError
from apexdevkit.fastapi import RestfulResource, RestfulService
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.router import Dependency
from apexdevkit.testing import RestRequest, RestTransport
from tests.appler.cli import alt_setup
from tests.entities import Apple

_PARENT = RestfulName("apple")
_CHILD = RestfulName("price")


def _transport(using: Dependency[Any]) -> RestTransport:
    return RestTransport(
        resource=RestfulName("apple"),
        transport=Httpx(
            TestClient(
                alt_setup(using),
                base_url="http://testserver/apples",
            )
        ),
    )


@dataclass(frozen=True)
class _Missing(RestfulService[Apple]):
    kept: str

    @override
    def read_one(self, item_id: str) -> Apple:
        raise DoesNotExistError(self.kept)


@dataclass(kw_only=True)
class _Waiting(RestfulResource.Builder[Apple]):
    """Holds a request until another one is at the same point."""

    keeps: str
    both: Barrier = field(default_factory=lambda: Barrier(2, timeout=5))

    def service(self) -> RestfulService[Apple]:
        self.both.wait()

        return _Missing(getattr(self, self.keeps))


def _user(request: Request) -> str:
    return str(request.path_params["apple_id"])


def test_should_build_dependable_with_user(faker: Faker) -> None:
    user = faker.name()
    builder = MagicMock(spec=RestfulResource.Builder)
    dependency = DependableBuilder.from_builder(builder).with_user(lambda: user)

    RestRequest().using(_transport(dependency)).read()

    builder.with_user.assert_called_once_with(user)
    builder.with_user().build.assert_called_once()


def test_should_build_dependable_with_parent(faker: Faker) -> None:
    parent_id = str(faker.uuid4())
    builder = MagicMock(spec=RestfulResource.Builder)
    dependency = DependableBuilder.from_builder(builder).with_parent(_PARENT)

    (
        RestRequest()
        .item(with_id=parent_id)
        .sub_resource(name=_CHILD)
        .using(_transport(dependency))
        .read()
        .ensure(http_code=200)
        .and_api_success()
    )

    builder.with_parent.assert_called_once_with(parent_id)
    builder.with_parent().build.assert_called_once()


def test_should_not_build_dependable_when_no_parent(faker: Faker) -> None:
    parent_id = str(faker.uuid4())
    builder = MagicMock(spec=RestfulResource.Builder)
    builder.with_parent.side_effect = DoesNotExistError(parent_id)

    dependency = DependableBuilder.from_builder(builder).with_parent(_PARENT)
    (
        RestRequest()
        .item(with_id=parent_id)
        .sub_resource(name=_CHILD)
        .using(_transport(dependency))
        .read()
        .ensure(http_code=404)
        .and_api_fail()
        .with_code(404)
        .and_message(
            f"An item<{_PARENT.singular.capitalize()}> "
            f"with id<{parent_id}> does not exist."
        )
    )


def test_should_keep_the_user_of_each_parallel_request() -> None:
    builder = _Waiting(formatter=Apple.formatter(), keeps="user")
    dependency = DependableBuilder.from_builder(builder).with_user(_user)
    transport = _transport(dependency)

    def read(name: str) -> None:
        (
            RestRequest()
            .item(with_id=name)
            .using(transport)
            .read()
            .ensure(http_code=404)
            .and_api_fail()
            .with_code(404)
            .and_message(f"An item<Apple> with id<{name}> does not exist.")
        )

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(read, ["alice", "bob"]))


def test_should_keep_the_parent_of_each_parallel_request() -> None:
    builder = _Waiting(formatter=Apple.formatter(), keeps="parent_id")
    dependency = DependableBuilder.from_builder(builder).with_parent(_PARENT)
    transport = _transport(dependency)

    def read(name: str) -> None:
        (
            RestRequest()
            .item(with_id=name)
            .sub_resource(name=_CHILD)
            .item(with_id="1")
            .using(transport)
            .read()
            .ensure(http_code=404)
            .and_api_fail()
            .with_code(404)
            .and_message(f"An item<Price> with id<{name}> does not exist.")
        )

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(read, ["alice", "bob"]))
