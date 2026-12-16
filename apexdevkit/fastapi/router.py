from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Annotated, Any, Protocol, Self

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import JSONResponse
from pypebbles import FluentDict

from apexdevkit.fastapi.endpoints import RestfulEndpoints
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.response import RestfulResponse
from apexdevkit.fastapi.routes import (
    HiddenUnderscoreRoutes,
    PlainRoutes,
    Routes,
    UniqueRoutes,
)
from apexdevkit.fastapi.schema import RestfulSchema, Schema, SchemaFields
from apexdevkit.fastapi.service import RestfulResource

RawItem = Mapping[str, Any]


_Response = JSONResponse | dict[str, Any]


class Dependency[T](Protocol):  # pragma: no cover
    """Provides the `RestfulResource` type that route handlers resolve per request."""

    def as_dependable(self) -> type[RestfulResource[T]]:
        pass


@dataclass
class RestfulRouter[T]:
    """Fluent builder of the REST routes of one resource.

    Call `with_fields` first, and set a default dependency with
    `with_default_dependency` (or pass a dependency to each route). Then add routes with
    the `with_*` methods, or `default()`, and finish with `build()` to get the
    `APIRouter`.

    Routes (`<name>_id` is the singular name with `-` replaced by `_`):

        with_create_one     POST    ""
        with_read_one       GET     "/{<name>_id}"
        with_read_all       GET     ""
        with_read_many      GET     ""            optional query parameters
        with_update_one     PATCH   "/{<name>_id}"
        with_replace_one    PUT     ""            the item, with its id, is in the body
        with_delete_one     DELETE  "/{<name>_id}"

    A method and path can only have one route, so adding a second one raises
    `ValueError`. That includes `with_read_all` and `with_read_many`, which share
    `GET ""`, and any `with_*` call after `default()` for a route it already added.
    `default()` adds create, read one, read all, update and delete, but not replace or
    read many. Every route accepts `is_documented=False` to hide it from the OpenAPI
    schema.
    """

    name: RestfulName

    parent: RestfulName | None = None
    router: APIRouter = field(default_factory=APIRouter)

    _schema: RestfulSchema = field(init=False)
    _dependency: Dependency[T] | None = field(init=False, default=None)

    @classmethod
    def named(cls, singular: str, *, plural: str | None = None) -> "RestfulRouter[T]":
        """Create a router for `singular`. `plural` defaults to the pluralized name."""
        if plural:
            return cls(RestfulName(singular, plural))

        return cls(RestfulName(singular))

    def child_of(self, singular: str, *, plural: str | None = None) -> Self:
        """Mark this router as nested under the `singular` resource.

        The parent name is used to prefix the generated OpenAPI model names.
        """
        self.parent = RestfulName(singular)

        if plural:
            self.parent = RestfulName(singular, plural)

        return self

    @property
    def endpoints(self) -> RestfulEndpoints:
        """The route handler factory for this resource."""
        return RestfulEndpoints(RestfulResponse(self.name))

    @property
    def _routes(self) -> Routes:
        return HiddenUnderscoreRoutes(
            inner=UniqueRoutes(
                router=self.router,
                inner=PlainRoutes(router=self.router),
            )
        )

    @property
    def id_alias(self) -> str:
        """Name of the path parameter that carries the item id."""
        return self.name.singular.replace("-", "_") + "_id"

    @property
    def item_path(self) -> str:
        """Path of a single item, such as `/{apple_id}`."""
        return "/{" + self.id_alias + "}"

    def with_fields(self, value: SchemaFields) -> Self:
        """Set the schema fields. Required before any route is added."""
        self._schema = RestfulSchema(
            name=self.name,
            fields=value,
            generator=self._schema_generator,
        )

        return self

    @property
    def _schema_generator(self) -> Schema:
        if self.parent:
            return Schema(
                self.parent.singular.capitalize() + self.name.singular.capitalize()
            )

        return Schema(self.name.singular.capitalize())

    def with_tag(self, value: list[str | Enum]) -> Self:
        """Set the OpenAPI tags of every route in this router."""
        self.router.tags = value

        return self

    def with_default_dependency(self, value: Dependency[T]) -> Self:
        """Set the dependency used by every route that is not given its own."""
        self._dependency = value

        return self

    def with_create_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `POST` to create an item. Answers 201, and 409 if it already exists."""
        self._routes.add(
            "",
            self.endpoints.create_one_endpoint(
                Service=self._resolve(dependency),
                Item=Annotated[
                    RawItem,
                    Depends(self._schema.for_create_one()),
                ],
            ),
            methods=["POST"],
            status_code=201,
            responses={409: {}},
            response_model=self._schema.for_item(),
            include_in_schema=is_documented,
            summary="Create One",
        )

        return self

    def with_read_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `GET /{id}` to read one item. Answers 404 if it does not exist."""
        self._routes.add(
            self.item_path,
            self.endpoints.read_one_endpoint(
                Service=self._resolve(dependency),
                ItemId=Annotated[
                    str,
                    Path(alias=self.id_alias),
                ],
            ),
            methods=["GET"],
            status_code=200,
            responses={404: {}},
            response_model=self._schema.for_item(),
            include_in_schema=is_documented,
            summary="Read One",
        )

        return self

    def with_read_many(
        self,
        query: FluentDict[Any],
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `GET` with the optional `query` fields as query parameters.

        The service receives them in `RestfulService.read_many`, which must be
        overridden; parameters that were not sent arrive as `None`. Raises
        `ValueError` if `GET ""` is already taken, for example by `with_read_all` or
        `default()`.
        """
        self._routes.add(
            "",
            self.endpoints.read_many_endpoint(
                Service=self._resolve(dependency),
                QueryParams=Annotated[
                    Schema(self.name.singular).optional_schema_for(
                        action="ReadMany",
                        fields=query,
                    ),
                    Query(),
                ],
            ),
            methods=["GET"],
            status_code=200,
            responses={},
            response_model=self._schema.for_collection(),
            include_in_schema=is_documented,
            summary="Read Many",
        )

        return self

    def with_read_all(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `GET` to read every item.

        Raises `ValueError` if `GET ""` is already taken, for example by
        `with_read_many`.
        """
        self._routes.add(
            "",
            self.endpoints.read_all_endpoint(
                Service=self._resolve(dependency),
            ),
            methods=["GET"],
            status_code=200,
            responses={},
            response_model=self._schema.for_collection(),
            include_in_schema=is_documented,
            summary="Read All",
        )

        return self

    def with_update_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `PATCH /{id}` to update some fields of an item. 404 if missing."""
        self._routes.add(
            self.item_path,
            self.endpoints.update_one_endpoint(
                Service=self._resolve(dependency),
                ItemId=Annotated[
                    str,
                    Path(alias=self.id_alias),
                ],
                Updates=Annotated[
                    RawItem,
                    Depends(self._schema.for_update_one()),
                ],
            ),
            methods=["PATCH"],
            status_code=200,
            responses={404: {}},
            response_model=self._schema.for_no_data(),
            include_in_schema=is_documented,
            summary="Update One",
        )

        return self

    def with_replace_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `PUT` to replace an item, identified by the id in the body.

        Answers 404 if it does not exist.
        """
        self._routes.add(
            "",
            self.endpoints.replace_one_endpoint(
                Service=self._resolve(dependency),
                Item=Annotated[
                    RawItem,
                    Depends(self._schema.for_replace_one()),
                ],
            ),
            methods=["PUT"],
            status_code=200,
            responses={404: {}},
            response_model=self._schema.for_no_data(),
            include_in_schema=is_documented,
            summary="Replace One",
        )

        return self

    def with_delete_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `DELETE /{id}` to delete an item. Answers 404 if it does not exist."""
        self._routes.add(
            self.item_path,
            self.endpoints.delete_one_endpoint(
                Service=self._resolve(dependency),
                ItemId=Annotated[
                    str,
                    Path(alias=self.id_alias),
                ],
            ),
            methods=["DELETE"],
            status_code=200,
            responses={404: {}},
            response_model=self._schema.for_no_data(),
            include_in_schema=is_documented,
            summary="Delete One",
        )

        return self

    def with_sub_resource(self, **names: APIRouter) -> Self:
        """Mount child routers under `/{<name>_id}/<key>` for each keyword argument."""
        for name, router in names.items():
            self.router.include_router(router, prefix=f"{self.item_path}/{name}")

        return self

    def default(self) -> Self:
        """Add the standard routes: create, read one, read all, update and delete."""
        return (
            self.with_create_one()
            .with_read_one()
            .with_read_all()
            .with_update_one()
            .with_delete_one()
        )

    def build(self) -> APIRouter:
        """Return the finished `APIRouter`."""
        return self.router

    def _resolve(self, dependency: Dependency[T] | None) -> type[RestfulResource[T]]:
        """Pick the route's own dependency, else the default one.

        Fails an assertion if neither is set.
        """
        resolved = dependency or self._dependency
        assert resolved, "One of default or endpoint dependency must be specified"

        return resolved.as_dependable()
