from __future__ import annotations

import inspect
from typing import get_args

import pytest
from fastapi import APIRouter
from fastapi.routing import APIRoute
from pydantic import BaseModel

from apexdevkit.fastapi import (
    ChildRoutes,
    FastApiBuilder,
    RestfulResource,
    RestfulRouter,
    RestfulRoutes,
    RestfulService,
)
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.endpoints import RestfulEndpoints
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.router import Dependency
from apexdevkit.fastapi.schema import EmptyFields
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
def router(dependency: Dependency[Apple]) -> RestfulRoutes[Apple]:
    return (
        RestfulRouter[Apple]
        .named("apple")
        .with_fields(AppleFields())
        .with_default_dependency(dependency)
        .routes()
    )


def test_should_not_add_read_many_after_default(router: RestfulRoutes[Apple]) -> None:
    router.default()

    with pytest.raises(ValueError, match="already added by 'Read Many'"):
        router.with_read_many()


def test_should_not_override_default_route_dependency(
    router: RestfulRoutes[Apple],
    dependency: Dependency[Apple],
) -> None:
    router.default()

    with pytest.raises(ValueError, match=r"GET '/\{apple_id\}' .* 'Read One'"):
        router.with_read_one(dependency)


@pytest.mark.parametrize(
    "route",
    [
        "with_create_one",
        "with_read_one",
        "with_read_many",
        "with_update_one",
        "with_replace_one",
        "with_delete_one",
    ],
)
def test_should_not_add_the_same_route_twice(
    router: RestfulRoutes[Apple],
    route: str,
) -> None:
    getattr(router, route)()

    with pytest.raises(ValueError, match="is already added by"):
        getattr(router, route)()


def test_should_add_replace_one_after_default(router: RestfulRoutes[Apple]) -> None:
    router.default().with_replace_one()


def test_should_add_read_many_to_sub_resource(
    router: RestfulRoutes[Apple],
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .with_read_many()
    )

    router.with_read_many().with_sub_resource(prices=prices.build())


def test_should_add_sub_resource_with_dash_in_name(
    router: RestfulRoutes[Apple],
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .default()
    )

    router.default().with_sub_resource(**{"price-list": prices.build()})


def test_should_build_the_plain_router_it_was_given(
    dependency: Dependency[Apple],
) -> None:
    plain = APIRouter()

    built = (
        RestfulRouter[Apple](RestfulName("apple"), router=plain)
        .with_fields(AppleFields())
        .with_default_dependency(dependency)
        .routes()
        .default()
        .build()
    )

    assert built is plain
    assert type(built) is APIRouter


def test_should_not_add_a_route_the_given_router_already_has(
    dependency: Dependency[Apple],
) -> None:
    plain = APIRouter()
    plain.add_api_route("", lambda: None, methods=["GET"], summary="Custom")
    routes = (
        RestfulRouter[Apple](RestfulName("apple"), router=plain)
        .with_fields(AppleFields())
        .with_default_dependency(dependency)
        .routes()
    )

    with pytest.raises(ValueError, match="GET '' is already added by 'Custom'"):
        routes.with_read_many()


def test_should_name_item_id_after_resource(router: RestfulRoutes[Apple]) -> None:
    assert router.id_alias == "apple_id"
    assert router.item_path == "/{apple_id}"
    assert isinstance(router.endpoints, RestfulEndpoints)


def test_should_require_a_dependency() -> None:
    routes = RestfulRouter[Apple].named("apple").routes()

    with pytest.raises(AssertionError, match="dependency must be specified"):
        routes.with_read_many()


def test_should_add_routes_without_fields(dependency: Dependency[Apple]) -> None:
    built = (
        RestfulRouter[Apple]
        .named("apple")
        .with_default_dependency(dependency)
        .routes()
        .with_read_one()
        .build()
    )

    assert _item_fields(built.routes[0]) == []


def test_should_add_routes_to_a_child_without_fields(
    dependency: Dependency[Apple],
) -> None:
    built = (
        RestfulRouter[Apple]
        .named("price")
        .with_default_dependency(dependency)
        .child_of("apple")
        .default()
        .build()
    )

    assert len(built.routes) == 5


def test_should_document_a_router_without_fields(
    dependency: Dependency[Apple],
) -> None:
    router = (
        RestfulRouter[Apple]
        .named("apple")
        .with_default_dependency(dependency)
        .routes()
        .default()
        .build()
    )

    schemas = FastApiBuilder().with_route(apples=router).build().openapi()
    assert {"AppleItem", "AppleCreate", "AppleUpdate"} <= set(
        schemas["components"]["schemas"]
    )


def test_should_query_by_the_queryable_fields(router: RestfulRoutes[Apple]) -> None:
    built = router.with_read_many().build()

    assert _query_model(built).model_fields.keys() == {"color"}


def test_should_not_query_by_anything_without_queryable_fields(
    dependency: Dependency[Apple],
) -> None:
    built = (
        RestfulRouter[Apple]
        .named("apple")
        .with_default_dependency(dependency)
        .routes()
        .with_read_many()
        .build()
    )

    assert _query_model(built).model_fields == {}


def test_should_prefix_read_many_query_with_the_parent(
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .with_read_many()
        .build()
    )

    assert _query_model_name(prices) == "ApplePriceReadMany"


def test_should_keep_the_fields_set_before_the_parent(
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .with_read_one()
        .build()
    )

    assert _item_fields(prices.routes[0]) == ["id", "value"]


def test_should_keep_the_tags_set_before_the_parent(
    dependency: Dependency[Apple],
) -> None:
    prices = (
        RestfulRouter[Apple]
        .named("price")
        .with_tag(["prices"])
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .default()
        .build()
    )

    assert prices.tags == ["prices"]


def test_should_keep_the_dependency_set_before_the_parent(
    dependency: Dependency[Apple],
) -> None:
    RestfulRouter[Apple].named("price").with_default_dependency(dependency).child_of(
        "apple"
    ).with_read_many()


def test_should_build_the_given_router_for_a_child(
    dependency: Dependency[Apple],
) -> None:
    plain = APIRouter()

    built = (
        RestfulRouter[Apple](RestfulName("price"), router=plain)
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .default()
        .build()
    )

    assert built is plain


def test_should_create_a_top_level_router_by_name() -> None:
    router = RestfulRouter[Apple].named("person", plural="people")

    assert isinstance(router, RestfulRouter)
    assert (router.name.singular, router.name.plural) == ("person", "people")


def test_should_not_give_a_top_level_router_a_parent() -> None:
    with pytest.raises(TypeError):
        RestfulRouter[Apple](RestfulName("apple"), parent=RestfulName("fruit"))  # type: ignore[call-arg]


def test_should_create_a_child_router_with_its_parent() -> None:
    child = RestfulRouter[Apple].named("price").child_of("apple", plural="apples")

    assert isinstance(child, ChildRoutes)
    assert (child.name.singular, child.parent.singular, child.parent.plural) == (
        "price",
        "apple",
        "apples",
    )


def test_should_not_create_a_child_router_without_a_parent() -> None:
    with pytest.raises(TypeError):
        ChildRoutes[Apple](  # type: ignore[call-arg]
            name=RestfulName("price"),
            router=APIRouter(),
            fields=EmptyFields(),
        )


def test_should_not_nest_a_child_router_under_itself() -> None:
    child = RestfulRouter[Apple].named("price").child_of("apple")

    assert not hasattr(child, "child_of")


def test_should_create_a_top_level_router_from_the_configuration() -> None:
    routes = RestfulRouter[Apple].named("apple").routes()

    assert isinstance(routes, RestfulRoutes)
    assert not hasattr(routes, "parent")


def test_should_not_add_routes_while_configuring() -> None:
    config = RestfulRouter[Apple].named("apple")

    assert not any(hasattr(config, name) for name in ("with_read_one", "default"))
    assert not any(hasattr(config, name) for name in ("with_sub_resource", "build"))


def test_should_not_configure_while_adding_routes(router: RestfulRoutes[Apple]) -> None:
    assert not any(
        hasattr(router, name)
        for name in ("with_fields", "with_default_dependency", "with_tag")
    )


def test_should_mount_a_sub_resource_on_a_child_router(
    dependency: Dependency[Apple],
) -> None:
    child = (
        RestfulRouter[Apple]
        .named("price")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("apple")
        .with_read_many()
    )

    grandchild = (
        RestfulRouter[Apple]
        .named("history")
        .with_fields(PriceFields())
        .with_default_dependency(dependency)
        .child_of("price")
        .with_read_many()
    )

    child.with_sub_resource(histories=grandchild.build())


def test_should_fix_the_fields_when_the_routes_are_created(
    dependency: Dependency[Apple],
) -> None:
    config = (
        RestfulRouter[Apple]
        .named("apple")
        .with_fields(AppleFields())
        .with_default_dependency(dependency)
    )
    routes = config.routes()

    config.with_fields(PriceFields())
    built = routes.with_read_one().build()

    assert _item_fields(built.routes[0]) == list(AppleFields().readable())


def test_should_fix_the_dependency_when_the_routes_are_created(
    dependency: Dependency[Apple],
) -> None:
    config = RestfulRouter[Apple].named("apple")
    routes = config.routes()

    config.with_default_dependency(dependency)

    with pytest.raises(AssertionError, match="dependency must be specified"):
        routes.with_read_one()


def test_should_keep_the_tags_set_before_the_routes(
    dependency: Dependency[Apple],
) -> None:
    built = (
        RestfulRouter[Apple]
        .named("apple")
        .with_tag(["apples"])
        .with_default_dependency(dependency)
        .routes()
        .default()
        .build()
    )

    assert built.tags == ["apples"]


def test_should_take_the_fields_as_an_argument(
    dependency: Dependency[Apple],
) -> None:
    built = (
        RestfulRouter[Apple](RestfulName("price"), fields=PriceFields())
        .with_default_dependency(dependency)
        .routes()
        .with_read_one()
        .build()
    )

    assert _item_fields(built.routes[0]) == ["id", "value"]


def test_should_use_the_fields_that_were_assigned(
    dependency: Dependency[Apple],
) -> None:
    config = RestfulRouter[Apple].named("price").with_default_dependency(dependency)
    config.fields = PriceFields()

    built = config.routes().with_read_one().build()

    assert _item_fields(built.routes[0]) == ["id", "value"]


def test_should_share_the_models_between_routes(
    router: RestfulRoutes[Apple],
) -> None:
    built = router.with_create_one().with_read_one().build()

    assert _item_model(built.routes[0]) is _item_model(built.routes[1])


def _item_model(route: object) -> type[BaseModel]:
    assert isinstance(route, APIRoute)
    assert route.response_model is not None
    item = route.response_model.model_fields["data"].annotation
    model = next(iter(item.model_fields.values())).annotation

    assert isinstance(model, type)
    assert issubclass(model, BaseModel)

    return model


def _item_fields(route: object) -> list[str]:
    return list(_item_model(route).model_fields)


def _query_model(router: APIRouter) -> type[BaseModel]:
    [route] = router.routes
    assert isinstance(route, APIRoute)
    parameter = inspect.signature(route.endpoint).parameters["params"]
    model: type[BaseModel] = get_args(parameter.annotation)[0]

    return model


def _query_model_name(router: APIRouter) -> str:
    return _query_model(router).__name__
