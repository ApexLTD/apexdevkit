import pytest

from apexdevkit.repository.sql import field


def test_add_returns_same_field_set() -> None:
    field_set = field.SqlFieldSet()
    sql_field = field.SqlField("name")

    actual = field_set.add(sql_field)

    assert actual is field_set


def test_add_appends_field_to_items() -> None:
    field_set = field.SqlFieldSet()
    sql_field = field.SqlField("name")

    field_set.add(sql_field)

    assert [sql_field] == field_set.items


def test_id_field_returns_identifier_field() -> None:
    id_field = field.SqlField("id").as_id()
    field_set = field.SqlFieldSet([field.SqlField("name"), id_field])

    actual = field_set.id_field

    assert id_field == actual


def test_id_field_raises_when_identifier_is_missing() -> None:
    field_set = field.SqlFieldSet([field.SqlField("name")])

    with pytest.raises(RuntimeError, match=r"FieldSet does not contain Id field."):
        _ = field_set.id_field


def test_add_raises_when_identifier_already_exists() -> None:
    field_set = field.SqlFieldSet([field.SqlField("id").as_id()])

    with pytest.raises(ValueError, match=r"Pass only one identifier key."):
        field_set.add(field.SqlField("other_id").as_id())


def test_parent_returns_parent_field() -> None:
    parent_field = field.SqlField("parent_id").parent("parent-1")
    field_set = field.SqlFieldSet([field.SqlField("id").as_id(), parent_field])

    actual = field_set.parent

    assert parent_field == actual


def test_parent_returns_none_when_parent_is_missing() -> None:
    field_set = field.SqlFieldSet([field.SqlField("id").as_id()])

    assert field_set.parent is None


def test_add_raises_when_parent_already_exists() -> None:
    field_set = field.SqlFieldSet([field.SqlField("parent_id").parent("parent-1")])

    with pytest.raises(ValueError, match=r"Pass only one parent key."):
        field_set.add(field.SqlField("other_parent_id").parent("parent-2"))


def test_add_raises_when_not_none_fixed_value_is_not_filter() -> None:
    field_set = field.SqlFieldSet()
    sql_field = field.SqlField("name").fixed(field.NotNone())

    with pytest.raises(ValueError, match=r"Only filter fields can be 'not null'."):
        field_set.add(sql_field)


def test_for_ordering_returns_ordered_fields() -> None:
    ordered_field = field.SqlField("name").order_by()
    unordered_field = field.SqlField("description")
    field_set = field.SqlFieldSet([ordered_field, unordered_field])

    actual = list(field_set.for_ordering())

    assert [ordered_field] == actual


def test_for_filtering_returns_filter_fields_with_values() -> None:
    filter_field = field.SqlField("status").filter(["active"])
    empty_filter_field = field.SqlField("type").filter([])
    plain_field = field.SqlField("name")
    field_set = field.SqlFieldSet([filter_field, empty_filter_field, plain_field])

    actual = list(field_set.for_filtering())

    assert [filter_field] == actual


def test_for_update_excludes_id_parent_and_read_only_fields() -> None:
    update_field = field.SqlField("name")
    id_field = field.SqlField("id").as_id()
    parent_field = field.SqlField("parent_id").parent("parent-1")
    read_only_field = field.SqlField("created_at").read_only()
    field_set = field.SqlFieldSet(
        [update_field, id_field, parent_field, read_only_field]
    )

    actual = list(field_set.for_update())

    assert [update_field] == actual


def test_as_payload_includes_parent_fixed_and_filter_values() -> None:
    field_set = field.SqlFieldSet(
        [
            field.SqlField("parent_id").parent("parent-1"),
            field.SqlField("status").fixed("active"),
            field.SqlField("type").filter(["primary", None, field.NotNone()]),
        ]
    )

    actual = field_set.as_payload()

    assert actual == {
        "parent_id": "parent-1",
        "status": "active",
        "type_filter_0": "primary",
    }


def test_composites_returns_composite_field_names() -> None:
    first_field = field.SqlField("account_id").composite()
    second_field = field.SqlField("region_id").composite()
    field_set = field.SqlFieldSet(
        [field.SqlField("id").as_id(), first_field, second_field]
    )

    actual = field_set.composites()

    assert actual == ["account_id", "region_id"]


def test_composites_returns_id_field_name_when_composites_are_missing() -> None:
    field_set = field.SqlFieldSet([field.SqlField("id").as_id()])

    actual = field_set.composites()

    assert actual == ["id"]
