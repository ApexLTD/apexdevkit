from __future__ import annotations

from types import ModuleType

import pytest

import apexdevkit.fastapi
import apexdevkit.repository
import apexdevkit.repository.core
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.schema import SchemaFields
from apexdevkit.repository.core.interface import BatchRepository


@pytest.mark.parametrize(
    ("package", "name", "defined"),
    [
        (apexdevkit.fastapi, "DependableBuilder", DependableBuilder),
        (apexdevkit.fastapi, "RestfulName", RestfulName),
        (apexdevkit.fastapi, "SchemaFields", SchemaFields),
        (apexdevkit.repository, "BatchRepository", BatchRepository),
        (apexdevkit.repository.core, "BatchRepository", BatchRepository),
    ],
)
def test_should_export_what_consumers_import(
    package: ModuleType,
    name: str,
    defined: object,
) -> None:
    assert name in package.__all__
    assert getattr(package, name) is defined
