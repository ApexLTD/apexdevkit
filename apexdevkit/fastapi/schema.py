from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from functools import cached_property
from typing import Any

from pydantic import BaseModel, create_model
from pypebbles import FluentDict

from apexdevkit.fastapi.name import RestfulName


class SchemaFields(ABC):
    def writable(self) -> FluentDict[type]:
        return self.readable().drop("id")

    def editable(self) -> FluentDict[type]:
        return self.readable().drop("id")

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
    generator: "Schema"

    def __iter__(self) -> Iterator[type[BaseModel]]:
        """The models of the resource itself, not the response envelopes."""
        return iter(
            [
                self._readable,
                self._item,
                self._collection,
                self._create,
                self._update,
                self._replace,
            ]
        )

    @cached_property
    def _readable(self) -> type[BaseModel]:
        return self.generator.schema_for("", self.fields.readable())

    @cached_property
    def _item(self) -> type[BaseModel]:
        return self.generator.schema_for("Item", {self.name.singular: self._readable})

    @cached_property
    def _collection(self) -> type[BaseModel]:
        return self.generator.schema_for(
            "Collection",
            {
                self.name.plural: list[self._readable],
                "count": int,
            },
        )

    @cached_property
    def _create(self) -> type[BaseModel]:
        return self.generator.schema_for("Create", self.fields.writable())

    @cached_property
    def _update(self) -> type[BaseModel]:
        return self.generator.schema_for("Update", self.fields.editable())

    @cached_property
    def _replace(self) -> type[BaseModel]:
        return self.generator.schema_for("Replace", self.fields.readable())

    @cached_property
    def _item_response(self) -> type[BaseModel]:
        return self._response("ItemResponse", self._item)

    @cached_property
    def _collection_response(self) -> type[BaseModel]:
        return self._response("CollectionResponse", self._collection)

    @cached_property
    def _no_data_response(self) -> type[BaseModel]:
        return self._response("NoDataResponse", NoData)

    def _response(self, action: str, data: type[BaseModel]) -> type[BaseModel]:
        return self.generator.schema_for(
            action,
            FluentDict[type]().with_a(status=str).and_a(code=int).and_a(data=data),
        )

    @staticmethod
    def _body(model: type[BaseModel]) -> Callable[[BaseModel], dict[str, Any]]:
        def _(request: model) -> dict[str, Any]:
            return request.model_dump()

        return _

    def for_no_data(self) -> type[BaseModel]:
        return self._no_data_response

    def for_item(self) -> type[BaseModel]:
        return self._item_response

    def for_collection(self) -> type[BaseModel]:
        return self._collection_response

    def for_create_one(self) -> Callable[[BaseModel], dict[str, Any]]:
        return self._body(self._create)

    def for_update_one(self) -> Callable[[BaseModel], dict[str, Any]]:
        return self._body(self._update)

    def for_replace_one(self) -> Callable[[BaseModel], dict[str, Any]]:
        return self._body(self._replace)

    def for_read_many(self, fields: dict[str, Any]) -> type[BaseModel]:
        return self.generator.optional_schema_for("ReadMany", fields)


@dataclass(frozen=True)
class Schema:
    resource: str

    def schema_for(self, action: str, fields: dict[str, Any]) -> type[BaseModel]:
        return self._nested_schema_for(self.resource + action, fields)

    def optional_schema_for(
        self, action: str, fields: dict[str, Any]
    ) -> type[BaseModel]:
        return create_model(
            self.resource + action,
            **{
                field_name: (field_type | None, None)
                for field_name, field_type in fields.items()
            },
        )

    def _nested_schema_for(self, name: str, fields: dict[str, Any]) -> type[BaseModel]:
        model_fields = {}

        for field_name, field_type in fields.items():
            if isinstance(field_type, dict):
                model_fields[field_name] = self._nested_schema_for(
                    name + field_name.capitalize(),
                    field_type,
                )
            else:
                model_fields[field_name] = field_type

        return create_model(name, **model_fields)
