from __future__ import annotations

import inspect

import pytest
from pydantic import BaseModel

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


def names(models: object) -> list[str]:
    return [model.__name__ for model in models]  # type: ignore[attr-defined]


def test_should_iterate_the_models_of_the_resource(schema: RestfulSchema) -> None:
    assert names(schema) == [
        "Apple",
        "AppleItem",
        "AppleCollection",
        "AppleCreate",
        "AppleUpdate",
        "AppleReplace",
    ]


def test_should_iterate_the_same_models_whatever_was_asked_before(
    schema: RestfulSchema,
) -> None:
    schema.for_no_data()
    schema.for_item()
    schema.for_collection()

    assert names(schema)[1:3] == ["AppleItem", "AppleCollection"]
    assert len(list(schema)) == 6


def test_should_name_the_response_envelopes(schema: RestfulSchema) -> None:
    assert schema.for_item().__name__ == "AppleItemResponse"
    assert schema.for_collection().__name__ == "AppleCollectionResponse"
    assert schema.for_no_data().__name__ == "AppleNoDataResponse"


@pytest.mark.parametrize("envelope", ["for_item", "for_collection", "for_no_data"])
def test_should_wrap_the_data_in_a_status_and_a_code(
    schema: RestfulSchema,
    envelope: str,
) -> None:
    assert list(getattr(schema, envelope)().model_fields) == ["status", "code", "data"]


def test_should_put_the_models_of_the_resource_in_the_envelopes(
    schema: RestfulSchema,
) -> None:
    models = list(schema)

    assert schema.for_item().model_fields["data"].annotation is models[1]
    assert schema.for_collection().model_fields["data"].annotation is models[2]


def test_should_carry_no_data_in_the_empty_envelope(schema: RestfulSchema) -> None:
    assert schema.for_no_data().model_fields["data"].annotation is NoData


def test_should_not_describe_the_empty_data_model() -> None:
    # a docstring would become a description in every OpenAPI document
    assert "description" not in NoData.model_json_schema()


def test_should_build_each_model_once(schema: RestfulSchema) -> None:
    assert list(schema) == list(schema)
    assert all(a is b for a, b in zip(schema, schema, strict=True))
    assert schema.for_item() is schema.for_item()
    assert schema.for_collection() is schema.for_collection()
    assert schema.for_no_data() is schema.for_no_data()


@pytest.mark.parametrize(
    ("dependency", "position"),
    [
        ("for_create_one", 3),
        ("for_update_one", 4),
        ("for_replace_one", 5),
    ],
)
def test_should_parse_the_body_into_its_own_model(
    schema: RestfulSchema,
    dependency: str,
    position: int,
) -> None:
    parse = getattr(schema, dependency)()

    assert (
        inspect.signature(parse).parameters["request"].annotation
        is (list(schema)[position])
    )


def test_should_dump_the_parsed_body_to_a_dict(schema: RestfulSchema) -> None:
    create: type[BaseModel] = list(schema)[3]

    assert schema.for_create_one()(create.model_construct(code="A1", family=7)) == {
        "code": "A1",
        "family": 7,
    }
