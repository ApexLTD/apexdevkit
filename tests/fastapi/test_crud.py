from __future__ import annotations

import inspect
from typing import get_args

import pytest
from fastapi import APIRouter
from fastapi.routing import APIRoute
from pypebbles import JsonDict

from apexdevkit.fastapi import RestfulResource, RestfulService
from apexdevkit.fastapi.crud import CrudRoutes, RoutingName
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.endpoints import RestfulEndpoints
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.routes import PlainRoutes
from apexdevkit.fastapi.schema import RestfulSchema, Schema
from tests.appler.infra.rest import AppleFields
from tests.entities import Apple


@pytest.fixture
def service() -> type[RestfulResource[Apple]]:
    return DependableBuilder.from_builder(
        RestfulResource.PreBuilt(
            instance=RestfulService[Apple](),
            formatter=Apple.formatter(),
        )
    ).as_dependable()


@pytest.fixture
def crud() -> CrudRoutes[Apple]:
    name = RestfulName("apple")

    return CrudRoutes(
        name=name,
        schema=RestfulSchema(
            name=name,
            fields=AppleFields(),
            generator=Schema("Apple"),
        ),
    )


@pytest.mark.parametrize(
    ("operation", "expected"),
    [
        ("create_one", ("", "POST", 201, {409}, "Create One")),
        ("read_one", ("/{apple_id}", "GET", 200, {404}, "Read One")),
        ("read_all", ("", "GET", 200, set(), "Read All")),
        ("update_one", ("/{apple_id}", "PATCH", 200, {404}, "Update One")),
        ("replace_one", ("", "PUT", 200, {404}, "Replace One")),
        ("delete_one", ("/{apple_id}", "DELETE", 200, {404}, "Delete One")),
    ],
)
def test_should_describe_route(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
    operation: str,
    expected: tuple[str, str, int, set[int], str],
) -> None:
    route = getattr(crud, operation)(service)

    assert (
        route.path,
        route.methods[0],
        route.status_code,
        set(route.responses),
        route.summary,
    ) == expected
    assert len(route.methods) == 1
    assert route.is_documented


def test_should_describe_read_many(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
) -> None:
    route = crud.read_many(JsonDict().with_a(color=str), service)

    assert (route.path, route.methods, route.status_code, route.summary) == (
        "",
        ["GET"],
        200,
        "Read Many",
    )


def test_should_name_read_many_query_after_the_schema(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
) -> None:
    route = crud.read_many(JsonDict().with_a(color=str), service)

    model = get_args(inspect.signature(route.endpoint).parameters["params"].annotation)[
        0
    ]
    assert model.__name__ == "AppleReadMany"
    assert model().model_dump() == {"color": None}


def test_should_describe_route_as_not_documented(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
) -> None:
    assert not crud.read_all(service, is_documented=False).is_documented


def test_should_add_route_to_routes(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
) -> None:
    router = APIRouter()

    crud.update_one(service, is_documented=False).add_to(PlainRoutes(router=router))

    [route] = router.routes
    assert isinstance(route, APIRoute)
    assert (route.path, route.methods, route.status_code, route.summary) == (
        "/{apple_id}",
        {"PATCH"},
        200,
        "Update One",
    )
    assert not route.include_in_schema


def test_should_add_nothing_when_describing(
    crud: CrudRoutes[Apple],
    service: type[RestfulResource[Apple]],
) -> None:
    crud.create_one(service)

    assert APIRouter().routes == []


def test_should_name_item_id_after_resource() -> None:
    routing = RoutingName(RestfulName("apple-pie"))

    assert routing.id_alias == "apple_pie_id"
    assert routing.item_path == "/{apple_pie_id}"
    assert routing.item_id.__metadata__[0].alias == "apple_pie_id"
    assert isinstance(routing.endpoints, RestfulEndpoints)
