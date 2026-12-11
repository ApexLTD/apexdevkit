from enum import Enum, IntEnum, StrEnum

from apexdevkit.formatter import EnumFormatter


class UnitType(StrEnum):
    piece = "piece"
    kg = "kg"


class Color(Enum):
    red = "RED"
    green = "GREEN"


class Priority(IntEnum):
    low = 1
    high = 2


def test_should_load_str_enum() -> None:
    assert EnumFormatter(UnitType).load("kg") == UnitType.kg
    assert EnumFormatter(UnitType).load("piece") == UnitType.piece


def test_should_dump_str_enum() -> None:
    assert EnumFormatter(UnitType).dump(UnitType.kg) == "kg"
    assert EnumFormatter(UnitType).dump(UnitType.piece) == "piece"


def test_should_load_enum_by_value() -> None:
    assert EnumFormatter(Color).load("RED") == Color.red
    assert EnumFormatter(Color).load("GREEN") == Color.green


def test_should_dump_enum_value() -> None:
    assert EnumFormatter(Color).dump(Color.red) == "RED"
    assert EnumFormatter(Color).dump(Color.green) == "GREEN"


def test_should_load_int_enum() -> None:
    assert EnumFormatter(Priority).load(1) == Priority.low
    assert EnumFormatter(Priority).load(2) == Priority.high


def test_should_dump_int_enum() -> None:
    assert EnumFormatter(Priority).dump(Priority.low) == 1
    assert EnumFormatter(Priority).dump(Priority.high) == 2
