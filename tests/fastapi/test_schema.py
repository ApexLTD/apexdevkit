from __future__ import annotations

import pytest

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.schema import NoData, RestfulSchema, Schema
from tests.appler.infra.rest import AppleFields


@pytest.fixture
def schema() -> RestfulSchema:
    return RestfulSchema(
        name=RestfulName("apple"),
        fields=AppleFields(),
        generator=Schema("Apple"),
    )


def test_should_name_the_models_of_the_resource(schema: RestfulSchema) -> None:
    assert [
        schema.readable.__name__,
        schema.item.__name__,
        schema.collection.__name__,
        schema.create.__name__,
        schema.update.__name__,
        schema.replace.__name__,
    ] == [
        "Apple",
        "AppleItem",
        "AppleCollection",
        "AppleCreate",
        "AppleUpdate",
        "AppleReplace",
    ]


def test_should_name_the_response_envelopes(schema: RestfulSchema) -> None:
    assert schema.item_response.__name__ == "AppleItemResponse"
    assert schema.collection_response.__name__ == "AppleCollectionResponse"
    assert schema.no_data_response.__name__ == "AppleNoDataResponse"


@pytest.mark.parametrize(
    "envelope",
    ["item_response", "collection_response", "no_data_response"],
)
def test_should_wrap_the_data_in_a_status_and_a_code(
    schema: RestfulSchema,
    envelope: str,
) -> None:
    assert list(getattr(schema, envelope).model_fields) == ["status", "code", "data"]


def test_should_put_the_models_of_the_resource_in_the_envelopes(
    schema: RestfulSchema,
) -> None:
    item = schema.item_response.model_fields["data"].annotation
    collection = schema.collection_response.model_fields["data"].annotation

    assert item is schema.item
    assert collection is schema.collection


def test_should_carry_no_data_in_the_empty_envelope(schema: RestfulSchema) -> None:
    assert schema.no_data_response.model_fields["data"].annotation is NoData


def test_should_not_describe_the_empty_data_model() -> None:
    # a docstring would become a description in every OpenAPI document
    assert "description" not in NoData.model_json_schema()


@pytest.mark.parametrize(
    "model",
    [
        "readable",
        "item",
        "collection",
        "create",
        "update",
        "replace",
        "query",
        "item_response",
        "collection_response",
        "no_data_response",
    ],
)
def test_should_build_each_model_once(schema: RestfulSchema, model: str) -> None:
    assert getattr(schema, model) is getattr(schema, model)


def test_should_not_build_a_model_nobody_asked_for(schema: RestfulSchema) -> None:
    assert schema.item is not None

    assert "create" not in vars(schema)
    assert "item_response" not in vars(schema)


def test_should_query_by_the_queryable_fields(schema: RestfulSchema) -> None:
    assert schema.query.__name__ == "AppleReadMany"
    assert schema.query().model_dump() == {"color": None}
