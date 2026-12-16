from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import cached_property
from types import GenericAlias
from typing import Any

from pydantic import BaseModel, create_model
from pypebbles import FluentDict

from apexdevkit.fastapi.name import RestfulName


class SchemaFields(ABC):
    def writable(self) -> FluentDict[type]:
        return self.readable().drop("id")

    def editable(self) -> FluentDict[type]:
        return self.readable().drop("id")

    def queryable(self) -> FluentDict[type]:
        """The optional query parameters of `read_many`, none unless overridden."""
        return FluentDict[type]()

    @abstractmethod
    def readable(self) -> FluentDict[type]:  # pragma: no cover
        pass


class EmptyFields(SchemaFields):
    """Schema fields with no field at all, which is what a router starts with."""

    def readable(self) -> FluentDict[type]:
        return FluentDict[type]()


# The `data` of a response that carries none. A docstring here would show up as the
# description of the model in every OpenAPI document.
class NoData(BaseModel):
    pass


@dataclass(frozen=True)
class RestfulSchema:
    """The OpenAPI models of one resource, each built once when it is first used."""

    name: RestfulName
    fields: SchemaFields
    generator: Schema

    @cached_property
    def readable(self) -> type[BaseModel]:
        return self.generator.schema_for("", self.fields.readable())

    @cached_property
    def item(self) -> type[BaseModel]:
        return self.generator.schema_for("Item", {self.name.singular: self.readable})

    @cached_property
    def collection(self) -> type[BaseModel]:
        return self.generator.schema_for(
            "Collection",
            {
                # list[model], which cannot be written as a type for a variable
                self.name.plural: GenericAlias(list, (self.readable,)),
                "count": int,
            },
        )

    @cached_property
    def create(self) -> type[BaseModel]:
        return self.generator.schema_for("Create", self.fields.writable())

    @cached_property
    def update(self) -> type[BaseModel]:
        return self.generator.schema_for("Update", self.fields.editable())

    @cached_property
    def replace(self) -> type[BaseModel]:
        return self.generator.schema_for("Replace", self.fields.readable())

    @cached_property
    def item_response(self) -> type[BaseModel]:
        return self._response("ItemResponse", self.item)

    @cached_property
    def collection_response(self) -> type[BaseModel]:
        return self._response("CollectionResponse", self.collection)

    @cached_property
    def no_data_response(self) -> type[BaseModel]:
        return self._response("NoDataResponse", NoData)

    def _response(self, action: str, data: type[BaseModel]) -> type[BaseModel]:
        return self.generator.schema_for(
            action,
            FluentDict[type]().with_a(status=str).and_a(code=int).and_a(data=data),
        )

    @cached_property
    def query(self) -> type[BaseModel]:
        return self.generator.optional_schema_for("ReadMany", self.fields.queryable())


@dataclass(frozen=True)
class Schema:
    resource: str

    def schema_for(self, action: str, fields: dict[str, Any]) -> type[BaseModel]:
        return self._nested_schema_for(self.resource + action, fields)

    def optional_schema_for(
        self, action: str, fields: dict[str, Any]
    ) -> type[BaseModel]:
        definitions: dict[str, Any] = {
            field_name: (field_type | None, None)
            for field_name, field_type in fields.items()
        }

        return create_model(self.resource + action, **definitions)

    def _nested_schema_for(self, name: str, fields: dict[str, Any]) -> type[BaseModel]:
        model_fields: dict[str, Any] = {}

        for field_name, field_type in fields.items():
            if isinstance(field_type, dict):
                model_fields[field_name] = self._nested_schema_for(
                    name + field_name.capitalize(),
                    field_type,
                )
            else:
                model_fields[field_name] = field_type

        return create_model(name, **model_fields)
