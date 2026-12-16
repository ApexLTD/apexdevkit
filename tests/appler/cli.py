from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.requests import Request

from apexdevkit.error import DoesNotExistError, ExistsError, ForbiddenError
from apexdevkit.fastapi import (
    FastApiBuilder,
    RestfulRepository,
    RestfulResource,
    RestfulRouter,
    RestfulService,
)
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.router import Dependency
from apexdevkit.repository import InMemoryRepository
from apexdevkit.server import LoggingConfig, UvicornServer
from tests.entities import Apple

from .core.failure import FailingService
from .infra.rest import AppleFields, PriceFields


def setup(service: RestfulService[Apple] | None = None) -> FastAPI:
    dependency = DependableBuilder.from_builder(
        RestfulResource.PreBuilt(
            instance=service or RestfulService[Apple](),
            formatter=Apple.formatter(),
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
            .routes()
            .with_read_one()
            .with_create_one()
            .with_update_one()
            .with_replace_one()
            .with_delete_one()
            .with_read_many()
            .with_sub_resource(
                prices=RestfulRouter.named("price")
                .with_fields(PriceFields())
                .with_default_dependency(dependency)
                .child_of("apple")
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
                .routes()
                .with_sub_resource(
                    prices=(
                        RestfulRouter.named("price")
                        .with_fields(PriceFields())
                        .with_default_dependency(using)
                        .child_of("apple")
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


def serve(port: str, path: str) -> None:  # pragma: no cover
    """Serve the app over memory with a real `UvicornServer`, for `test_server.py`."""
    (
        UvicornServer(LoggingConfig().as_dict())
        .with_host("127.0.0.1")
        .and_port(port)
        .on_path(path)
        .before_run(lambda: _mark("before_run.txt"))
        .run(setup(RestfulRepository(InMemoryRepository[Apple]())))
    )


def _mark(name: str) -> None:  # pragma: no cover
    Path(name).write_text("done")


if __name__ == "__main__":  # pragma: no cover
    serve(sys.argv[1], sys.argv[2])
