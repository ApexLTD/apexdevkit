from __future__ import annotations

import re
import sys
from importlib import import_module
from pathlib import Path
from unittest.mock import ANY, MagicMock

import pytest
from fastapi.testclient import TestClient

README = Path(__file__).parent.parent / "README.md"
EXAMPLES = Path(__file__).parent / "readme_examples"

# README python blocks in order, and the checked module that holds each one
MODULES = ["entity", "repository", "mssql", "rest"]


def readme_blocks() -> list[list[str]]:
    text = README.read_text("utf-8")

    return [
        block.splitlines()
        for block in re.findall(r"```python\r?\n(.*?)```", text, re.DOTALL)
    ]


def is_subsequence(needle: list[str], haystack: list[str]) -> bool:
    lines = iter(haystack)

    return all(line in lines for line in needle)


def test_should_have_a_module_per_readme_example() -> None:
    assert len(readme_blocks()) == len(MODULES)


@pytest.mark.parametrize(("index", "module"), list(enumerate(MODULES)))
def test_should_keep_readme_example_in_sync(index: int, module: str) -> None:
    source = (EXAMPLES / f"{module}.py").read_text("utf-8").splitlines()

    assert is_subsequence(readme_blocks()[index], source), (
        f"README example {index + 1} differs from tests/readme_examples/{module}.py, "
        "update both"
    )


def test_should_store_book_in_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)  # the example creates books.db in the working directory

    example = import_module("tests.readme_examples.repository")

    assert example.books.read(example.book.id) == example.book


def test_should_store_book_in_sql_server(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in [
        ("DB_HOST", "localhost"),
        ("DB_USER", "sa"),
        ("DB_PASSWORD", "secret"),
        ("DB_NAME", "library"),
    ]:
        monkeypatch.setenv(name, value)

    stored = {"id": "1", "title": "Dune", "pages": 412}
    connect = MagicMock()
    connect.return_value.cursor.return_value.fetchone.return_value = stored
    monkeypatch.setattr("pymssql.connect", connect)
    monkeypatch.delitem(sys.modules, "tests.readme_examples.mssql", raising=False)

    example = import_module("tests.readme_examples.mssql")  # creates and reads a book

    assert example.book.title == "Dune"
    assert connect.call_args.kwargs["server"] == "localhost"
    assert connect.call_args.kwargs["port"] == "1433"
    executed = connect.return_value.cursor.return_value.execute.call_args_list
    assert "INTO [library].[book]" in executed[0].args[0]
    assert "FROM [library].[book]" in executed[1].args[0]


def test_should_serve_documented_envelope() -> None:
    example = import_module("tests.readme_examples.rest")

    response = TestClient(example.app).post(
        "/books", json={"title": "Dune", "pages": 412}
    )

    assert response.status_code == 201
    assert response.json() == {
        "status": "success",
        "code": 201,
        "data": {"book": {"id": ANY, "title": "Dune", "pages": 412}},
    }
