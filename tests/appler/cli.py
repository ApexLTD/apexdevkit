from __future__ import annotations

from typing import TYPE_CHECKING, Any

from fastapi.requests import Request
from pypebbles import JsonDict

from apexdevkit.error import DoesNotExistError, ExistsError, ForbiddenError
from apexdevkit.fastapi import FastApiBuilder, RestfulResource, RestfulRouter
from apexdevkit.fastapi.dependable import DependableBuilder

from .core.failure import FailingService
from .infra.rest import AppleFields, PriceFields
from .sample_api import AppleFormatter

if TYPE_CHECKING:
    from fastapi import FastAPI

    from apexdevkit.fastapi.router import Dependency


def setup(dependency: DependableBuilder) -> FastAPI:
    return (
        FastApiBuilder()
        .with_title("Apple API")
        .with_version("1.0.0")
        .with_description("Sample API for unit testing various testing routines")
        .with_route(
            apples=RestfulRouter.named("apple")
            .with_fields(AppleFields())
            .with_default_dependency(dependency.with_user(administrator))
            .with_read_one()
            .with_create_one()
            .with_update_one()
            .with_replace_one()
            .with_delete_one()
            .with_read_many(JsonDict().with_a(color=str))
            .with_sub_resource(
                prices=RestfulRouter.named("price")
                .child_of("apple")
                .with_fields(PriceFields())
                .with_default_dependency(dependency.with_user(administrator))
                .default()
                .build()
            )
            .build()
        )
        .build()
    )


def administrator(request: Request) -> None:
    if "Authorization" not in request.headers:
        return

    raise ValueError("Unauthorized")


def setup_failing() -> FastAPI:
    return (
        FastApiBuilder()
        .with_title("Apple API failing with various errors")
        .with_version("1.0.0")
        .with_description("Sample API for unit testing error handling of DevKit")
        .with_mounted(
            forbidden=setup(
                DependableBuilder.from_builder(
                    RestfulResource.PreBuilt(
                        instance=FailingService(ForbiddenError),
                        formatter=AppleFormatter(),
                    )
                )
            ),
            not_found=setup(
                DependableBuilder.from_builder(
                    RestfulResource.PreBuilt(
                        instance=FailingService(DoesNotExistError),
                        formatter=AppleFormatter(),
                    )
                )
            ),
            exists=setup(
                DependableBuilder.from_builder(
                    RestfulResource.PreBuilt(
                        instance=FailingService(ExistsError),
                        formatter=AppleFormatter(),
                    )
                )
            ),
        )
        .build()
    )


def alt_setup(using: Dependency[Any]) -> FastAPI:
    return (
        FastApiBuilder()
        .with_route(
            apples=(
                RestfulRouter.named("apple")
                .with_fields(AppleFields())
                .with_default_dependency(using)
                .with_sub_resource(
                    prices=(
                        RestfulRouter.named("price")
                        .child_of("apple")
                        .with_fields(PriceFields())
                        .with_default_dependency(using)
                        .default()
                        .build()
                    )
                )
                .default()
                .build()
            )
        )
        .build()
    )
