from __future__ import annotations

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from apexdevkit.fastapi.routes import HiddenUnderscoreRoutes, PlainRoutes, UniqueRoutes


@pytest.fixture
def router() -> APIRouter:
    return APIRouter()


def hello() -> dict[str, str]:
    return {"hello": "world"}


def test_should_add_plain_route(router: APIRouter) -> None:
    PlainRoutes(router=router).add("/hello", hello, methods=["GET"])

    response = TestClient(_app(router)).get("/hello")

    assert response.json() == {"hello": "world"}


def test_should_add_the_same_path_with_another_method(router: APIRouter) -> None:
    routes = UniqueRoutes(router=router, inner=PlainRoutes(router=router))

    routes.add("/hello", hello, methods=["GET"])
    routes.add("/hello", hello, methods=["POST"])


def test_should_reject_the_same_method_and_path(router: APIRouter) -> None:
    routes = UniqueRoutes(router=router, inner=PlainRoutes(router=router))
    routes.add("/hello", hello, methods=["GET"], summary="First")

    with pytest.raises(ValueError, match="GET '/hello' is already added by 'First'"):
        routes.add("/hello", hello, methods=["get"])


def test_should_treat_a_missing_method_as_get(router: APIRouter) -> None:
    routes = UniqueRoutes(router=router, inner=PlainRoutes(router=router))
    routes.add("/hello", hello)

    with pytest.raises(ValueError, match="GET '/hello'"):
        routes.add("/hello", hello, methods=["GET"])


def test_should_include_the_router_prefix_in_the_path() -> None:
    router = APIRouter(prefix="/api")
    routes = UniqueRoutes(router=router, inner=PlainRoutes(router=router))
    routes.add("/hello", hello, methods=["GET"])

    with pytest.raises(ValueError, match="GET '/api/hello'"):
        routes.add("/hello", hello, methods=["GET"])


def test_should_serve_a_dashed_path_under_an_underscore_too(router: APIRouter) -> None:
    HiddenUnderscoreRoutes(inner=PlainRoutes(router=router)).add(
        "/some-thing", hello, methods=["GET"]
    )
    client = TestClient(_app(router))

    assert client.get("/some-thing").json() == {"hello": "world"}
    assert client.get("/some_thing").json() == {"hello": "world"}


def test_should_hide_the_underscore_path_from_the_schema(router: APIRouter) -> None:
    HiddenUnderscoreRoutes(inner=PlainRoutes(router=router)).add(
        "/some-thing", hello, methods=["GET"]
    )

    assert list(_app(router).openapi()["paths"]) == ["/some-thing"]


def test_should_not_add_a_second_route_without_a_dash(router: APIRouter) -> None:
    HiddenUnderscoreRoutes(inner=PlainRoutes(router=router)).add(
        "/something", hello, methods=["GET"]
    )

    assert len(router.routes) == 1


def test_should_reject_an_underscore_path_that_is_already_taken(
    router: APIRouter,
) -> None:
    routes = HiddenUnderscoreRoutes(
        inner=UniqueRoutes(router=router, inner=PlainRoutes(router=router))
    )
    routes.add("/some_thing", hello, methods=["GET"])

    with pytest.raises(ValueError, match="GET '/some_thing'"):
        routes.add("/some-thing", hello, methods=["GET"])


def _app(router: APIRouter) -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    return app
