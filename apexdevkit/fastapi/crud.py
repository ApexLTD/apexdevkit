from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated, Any

from fastapi import Depends, Path, Query

from apexdevkit.fastapi.endpoints import RestfulEndpoints
from apexdevkit.fastapi.response import RestfulResponse
from apexdevkit.fastapi.schema import Schema

if TYPE_CHECKING:
    from pypebbles import FluentDict

    from apexdevkit.fastapi.name import RestfulName
    from apexdevkit.fastapi.routes import Routes
    from apexdevkit.fastapi.schema import RestfulSchema
    from apexdevkit.fastapi.service import RestfulResource

RawItem = Mapping[str, Any]


def id_alias(name: RestfulName) -> str:
    """Name of the path parameter that carries the id of an item of `name`."""
    return name.singular.replace("-", "_") + "_id"


def item_path(name: RestfulName) -> str:
    """Path of a single item of `name`, such as `/{apple_id}`."""
    return "/{" + id_alias(name) + "}"


def endpoints(name: RestfulName) -> RestfulEndpoints:
    """The route handler factory for the resource `name`."""
    return RestfulEndpoints(RestfulResponse(name))


@dataclass(frozen=True, kw_only=True)
class CrudRoute:
    """Everything needed to add one route, before it is added anywhere."""

    path: str
    endpoint: Callable[..., Any]
    methods: list[str]
    status_code: int
    responses: dict[int | str, dict[str, Any]]
    response_model: Any
    summary: str
    is_documented: bool = True

    def add_to(self, routes: Routes) -> None:
        routes.add(
            self.path,
            self.endpoint,
            methods=self.methods,
            status_code=self.status_code,
            responses=self.responses,
            response_model=self.response_model,
            include_in_schema=self.is_documented,
            summary=self.summary,
        )


@dataclass(frozen=True, kw_only=True)
class CrudRoutes[T]:
    """Describes the CRUD routes of one resource. It adds nothing to a router.

    Each method takes the already resolved `service` dependency and returns the
    `CrudRoute` for one operation.
    """

    name: RestfulName
    schema: RestfulSchema

    def create_one(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path="",
            endpoint=endpoints(self.name).create_one_endpoint(
                Service=service,
                Item=Annotated[
                    RawItem,
                    Depends(self.schema.for_create_one()),
                ],
            ),
            methods=["POST"],
            status_code=201,
            responses={409: {}},
            response_model=self.schema.for_item(),
            summary="Create One",
            is_documented=is_documented,
        )

    def read_one(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path=item_path(self.name),
            endpoint=endpoints(self.name).read_one_endpoint(
                Service=service,
                ItemId=self._item_id,
            ),
            methods=["GET"],
            status_code=200,
            responses={404: {}},
            response_model=self.schema.for_item(),
            summary="Read One",
            is_documented=is_documented,
        )

    def read_many(
        self,
        query: FluentDict[Any],
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path="",
            endpoint=endpoints(self.name).read_many_endpoint(
                Service=service,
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
            response_model=self.schema.for_collection(),
            summary="Read Many",
            is_documented=is_documented,
        )

    def read_all(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path="",
            endpoint=endpoints(self.name).read_all_endpoint(Service=service),
            methods=["GET"],
            status_code=200,
            responses={},
            response_model=self.schema.for_collection(),
            summary="Read All",
            is_documented=is_documented,
        )

    def update_one(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path=item_path(self.name),
            endpoint=endpoints(self.name).update_one_endpoint(
                Service=service,
                ItemId=self._item_id,
                Updates=Annotated[
                    RawItem,
                    Depends(self.schema.for_update_one()),
                ],
            ),
            methods=["PATCH"],
            status_code=200,
            responses={404: {}},
            response_model=self.schema.for_no_data(),
            summary="Update One",
            is_documented=is_documented,
        )

    def replace_one(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path="",
            endpoint=endpoints(self.name).replace_one_endpoint(
                Service=service,
                Item=Annotated[
                    RawItem,
                    Depends(self.schema.for_replace_one()),
                ],
            ),
            methods=["PUT"],
            status_code=200,
            responses={404: {}},
            response_model=self.schema.for_no_data(),
            summary="Replace One",
            is_documented=is_documented,
        )

    def delete_one(
        self,
        service: type[RestfulResource[T]],
        *,
        is_documented: bool = True,
    ) -> CrudRoute:
        return CrudRoute(
            path=item_path(self.name),
            endpoint=endpoints(self.name).delete_one_endpoint(
                Service=service,
                ItemId=self._item_id,
            ),
            methods=["DELETE"],
            status_code=200,
            responses={404: {}},
            response_model=self.schema.for_no_data(),
            summary="Delete One",
            is_documented=is_documented,
        )

    @property
    def _item_id(self) -> Any:
        return Annotated[str, Path(alias=id_alias(self.name))]
