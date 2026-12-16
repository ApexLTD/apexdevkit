from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from functools import cached_property
from typing import Any, Protocol, Self

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from apexdevkit.fastapi.crud import CrudRoute, CrudRoutes, RoutingName
from apexdevkit.fastapi.endpoints import RestfulEndpoints
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.routes import (
    HiddenUnderscoreRoutes,
    PlainRoutes,
    Routes,
    UniqueRoutes,
)
from apexdevkit.fastapi.schema import EmptyFields, RestfulSchema, Schema, SchemaFields
from apexdevkit.fastapi.service import RestfulResource

_Response = JSONResponse | dict[str, Any]


class Dependency[T](Protocol):  # pragma: no cover
    """Provides the `RestfulResource` type that route handlers resolve per request."""

    def as_dependable(self) -> type[RestfulResource[T]]:
        pass


@dataclass(frozen=True, kw_only=True)
class _Routes[T](ABC):
    """Fluent builder of the REST routes of one resource.

    This is what `RestfulRoutes` and `ChildRoutes` share. They differ only in how
    the OpenAPI model names are built. Get one from `RestfulRouter.routes()` or
    `RestfulRouter.child_of(...)`, which fix the fields and the default dependency.

    Add routes with the `with_*` methods, or `default()`, passing a dependency to a
    route that should not use the default one, and finish with `build()` to get the
    `APIRouter`.

    Routes (`<name>_id` is the singular name with `-` replaced by `_`):

        with_create_one     POST    ""
        with_read_one       GET     "/{<name>_id}"
        with_read_many      GET     ""            optional query parameters
        with_update_one     PATCH   "/{<name>_id}"
        with_replace_one    PUT     ""            the item, with its id, is in the body
        with_delete_one     DELETE  "/{<name>_id}"

    A method and path can only have one route, so adding a second one raises
    `ValueError`, including any `with_*` call after `default()` for a route it already
    added. `default()` adds create, read one, read many, update and delete, but not
    replace. Every route accepts `is_documented=False` to hide it from the OpenAPI
    schema.
    """

    name: RestfulName
    router: APIRouter
    fields: SchemaFields
    dependency: Dependency[T] | None = None

    @property
    def endpoints(self) -> RestfulEndpoints:
        """The route handler factory for this resource."""
        return RoutingName(self.name).endpoints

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
        return RoutingName(self.name).id_alias

    @property
    def item_path(self) -> str:
        """Path of a single item, such as `/{apple_id}`."""
        return RoutingName(self.name).item_path

    @cached_property
    def _schema(self) -> RestfulSchema:
        return RestfulSchema(
            name=self.name,
            fields=self.fields,
            generator=self._schema_generator,
        )

    @property
    @abstractmethod
    def _schema_generator(self) -> Schema:  # pragma: no cover
        """Names the OpenAPI models of this resource."""

    def with_create_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `POST` to create an item. Answers 201, and 409 if it already exists."""
        service = self._resolve(dependency)

        return self._add(self._crud.create_one(service, is_documented=is_documented))

    def with_read_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `GET /{id}` to read one item. Answers 404 if it does not exist."""
        service = self._resolve(dependency)

        return self._add(self._crud.read_one(service, is_documented=is_documented))

    def with_read_many(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `GET` to read items, filtered by the `queryable` fields if it has any.

        The fields come from `SchemaFields.queryable`, none unless it is overridden,
        and are optional query parameters. The service receives them in
        `RestfulService.read_many`; parameters that were not sent arrive as `None`.
        Without a filter that default reads every item through `read_all`. Raises
        `ValueError` if `GET ""` is already taken, for example by `default()`.
        """
        service = self._resolve(dependency)

        return self._add(self._crud.read_many(service, is_documented=is_documented))

    def with_update_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `PATCH /{id}` to update some fields of an item. 404 if missing."""
        service = self._resolve(dependency)

        return self._add(self._crud.update_one(service, is_documented=is_documented))

    def with_replace_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `PUT` to replace an item, identified by the id in the body.

        Answers 404 if it does not exist.
        """
        service = self._resolve(dependency)

        return self._add(self._crud.replace_one(service, is_documented=is_documented))

    def with_delete_one(
        self,
        dependency: Dependency[T] | None = None,
        *,
        is_documented: bool = True,
    ) -> Self:
        """Add `DELETE /{id}` to delete an item. Answers 404 if it does not exist."""
        service = self._resolve(dependency)

        return self._add(self._crud.delete_one(service, is_documented=is_documented))

    def with_sub_resource(self, **names: APIRouter) -> Self:
        """Mount child routers under `/{<name>_id}/<key>` for each keyword argument."""
        for name, router in names.items():
            self.router.include_router(router, prefix=f"{self.item_path}/{name}")

        return self

    def default(self) -> Self:
        """Add the standard routes: create, read one, read many, update and delete."""
        return (
            self.with_create_one()
            .with_read_one()
            .with_read_many()
            .with_update_one()
            .with_delete_one()
        )

    def build(self) -> APIRouter:
        """Return the finished `APIRouter`."""
        return self.router

    @property
    def _crud(self) -> CrudRoutes[T]:
        return CrudRoutes(schema=self._schema)

    def _add(self, route: CrudRoute) -> Self:
        route.add_to(self._routes)

        return self

    def _resolve(self, dependency: Dependency[T] | None) -> type[RestfulResource[T]]:
        """Pick the route's own dependency, else the default one.

        Fails an assertion if neither is set.
        """
        resolved = dependency or self.dependency
        assert resolved, "One of default or endpoint dependency must be specified"

        return resolved.as_dependable()


@dataclass(frozen=True, kw_only=True)
class RestfulRoutes[T](_Routes[T]):
    """The routes of a top-level resource, from `RestfulRouter.routes()`."""

    @property
    def _schema_generator(self) -> Schema:
        return Schema(self.name.singular.capitalize())


@dataclass(frozen=True, kw_only=True)
class ChildRoutes[T](_Routes[T]):
    """The routes of a resource nested under `parent`, from `RestfulRouter.child_of`."""

    parent: RestfulName

    @property
    def _schema_generator(self) -> Schema:
        return Schema(
            self.parent.singular.capitalize() + self.name.singular.capitalize()
        )


@dataclass
class RestfulRouter[T]:
    """Configures the router of one resource. Start with `RestfulRouter.named(...)`.

    Say what an item looks like with `with_fields` or the `fields` argument, set a
    default dependency with `with_default_dependency` and the OpenAPI tags with
    `with_tag`. Then say what the resource is: `routes()` for a top-level one, or
    `child_of(...)` for one nested under another. Each returns the builder that adds
    the routes, with what was configured here fixed.
    """

    name: RestfulName
    router: APIRouter = field(default_factory=APIRouter)
    fields: SchemaFields = field(default_factory=EmptyFields)

    _dependency: Dependency[T] | None = field(init=False, default=None)

    @classmethod
    def named(cls, singular: str, *, plural: str | None = None) -> "RestfulRouter[T]":
        """Create a router for `singular`. `plural` defaults to the pluralized name."""
        if plural:
            return cls(RestfulName(singular, plural))

        return cls(RestfulName(singular))

    def with_fields(self, value: SchemaFields) -> Self:
        """Set the schema fields. Until then the models have no fields."""
        self.fields = value

        return self

    def with_tag(self, value: list[str | Enum]) -> Self:
        """Set the OpenAPI tags of every route in this router."""
        self.router.tags = value

        return self

    def with_default_dependency(self, value: Dependency[T]) -> Self:
        """Set the dependency used by every route that is not given its own."""
        self._dependency = value

        return self

    def routes(self) -> RestfulRoutes[T]:
        """Return the builder of the routes of a top-level resource."""
        return RestfulRoutes[T](
            name=self.name,
            router=self.router,
            fields=self.fields,
            dependency=self._dependency,
        )

    def child_of(self, singular: str, *, plural: str | None = None) -> ChildRoutes[T]:
        """Return the builder of the routes of a resource nested under `singular`.

        The OpenAPI model names get the parent name as a prefix.
        """
        return ChildRoutes[T](
            name=self.name,
            parent=RestfulName(singular, plural or ""),
            router=self.router,
            fields=self.fields,
            dependency=self._dependency,
        )
