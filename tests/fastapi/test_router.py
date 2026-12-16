from __future__ import annotations

import pytest
from pypebbles import JsonDict

from apexdevkit.fastapi import RestfulResource, RestfulRouter, RestfulService
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.router import Dependency
from tests.appler.infra.rest import AppleFields, PriceFields
from tests.entities import Apple


@pytest.fixture
def dependency() -> Dependency[Apple]:
    return DependableBuilder.from_builder(
        RestfulResource.PreBuilt(
            instance=RestfulService[Apple](),
            formatter=Apple.formatter(),
        )
    )


@pytest.fixture
def router(dependency: Dependency[Apple]) -> RestfulRouter[Apple]:
    return (
        RestfulRouter[Apple]
        .named("apple")
        .with_fields(AppleFields())
        .with_default_dependency(dependency)
    )


def test_should_not_add_read_many_after_read_all(router: RestfulRouter[Apple]) -> None:
    router.with_read_all()

    with pytest.raises(ValueError, match="already added by 'Read All'"):
        router.with_read_many(JsonDict().with_a(color=str))


def test_should_not_add_read_all_after_read_many(router: RestfulRouter[Apple]) -> None:
    router.with_read_many(JsonDict().with_a(color=str))

    with pytest.raises(ValueError, match="already added by 'Read Many'"):
        router.with_read_all()


def test_should_not_add_read_many_after_default(router: RestfulRouter[Apple]) -> None:
    router.default()

    with pytest.raises(ValueError, match="use only one of"):
        router.with_read_many(JsonDict().with_a(color=str))


def test_should_not_add_read_all_twice(router: RestfulRouter[Apple]) -> None:
    router.with_read_all()

    with pytest.raises(ValueError, match="use only one of"):
        router.with_read_all()


def test_should_add_read_all_to_sub_resource(
    router: RestfulRouter[Apple],
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .child_of("apple")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .with_read_all()
    )

    router.with_read_all().with_sub_resource(prices=prices.build())
