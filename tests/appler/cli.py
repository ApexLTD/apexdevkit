from __future__ import annotations

from typing import TYPE_CHECKING

from pypebbles import JsonDict

from apexdevkit.fastapi import FastApiBuilder, RestfulRouter
from tests.appler.sample_api import AppleFields, PriceFields

if TYPE_CHECKING:
    from fastapi import FastAPI

    from apexdevkit.fastapi.dependable import DependableBuilder


def setup(dependency: DependableBuilder) -> FastAPI:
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
            .with_read_many(JsonDict().with_a(color=str))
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
