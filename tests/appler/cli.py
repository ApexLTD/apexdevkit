from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from fastapi.requests import Request
from pypebbles import JsonDict

from apexdevkit.error import DoesNotExistError, ExistsError, ForbiddenError
from apexdevkit.fastapi import (
    FastApiBuilder,
    RestfulResource,
    RestfulRouter,
    RestfulService,
)
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.router import Dependency

from .core import Apple
from .core.failure import FailingService
from .infra.rest import AppleFields, PriceFields
from .sample_api import AppleFormatter


def setup(service: RestfulService[Apple] | None = None) -> FastAPI:
    dependency = DependableBuilder.from_builder(
        RestfulResource.PreBuilt(
            instance=service or RestfulService[Apple](),
            formatter=AppleFormatter(),
        )
    ).with_user(administrator)

    return (
        FastApiBuilder()
        .with_title("Apple API")
        .with_version("1.0.0")
        .with_description("Sample API for unit testing various testing routines")
        .with_route(
            apples=RestfulRouter.named("apple")
            .with_fields(AppleFields())
            .with_default_dependency(dependency)
            .with_read_one()
            .with_create_one()
            .with_update_one()
            .with_replace_one()
            .with_delete_one()
            # .with_read_many(JsonDict().with_a(color=str))
            .with_read_all()
            .with_sub_resource(
                prices=RestfulRouter.named("price")
                .child_of("apple")
                .with_fields(PriceFields())
                .with_default_dependency(dependency)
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
            forbidden=setup(FailingService(ForbiddenError)),
            not_found=setup(FailingService(DoesNotExistError)),
            exists=setup(FailingService(ExistsError)),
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
