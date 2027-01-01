# apexdevkit

Apex Development Tools for Python: a small library of shared building blocks for FastAPI
services. It gives you two things that normally get rewritten in every service:

- **A repository layer.** One `Repository` interface with in-memory, SQLite and MSSQL
  backends. SQL is generated from field declarations, so you don't hand-write CRUD queries.
- **A REST layer.** Fluent builders that turn a service plus a field schema into a full set of
  CRUD routes with OpenAPI models, consistent JSON responses and error handling.

Around those sit helpers for running the service (Uvicorn, Sentry, logging), formatting data
between raw dicts and dataclasses, and testing REST APIs.

Requires Python 3.13 or later. Maintained by Apex Dev (<dev@apex.ge>), licensed under the terms
in [LICENSE](LICENSE).

## Installation

```shell
pip install apexdevkit
# or
uv add apexdevkit
```

## Overview

| Package / module | What it provides |
|---|---|
| `apexdevkit.repository` | `Entity`, the `Repository` and `BatchRepository` protocols, `Database` and `DatabaseCommand`, plus `InMemoryRepository`, `SqliteRepository` and `MsSqlRepository`. SQL building blocks are in `apexdevkit.repository.sql` |
| `apexdevkit.fastapi` | `FastApiBuilder`, `RestfulRouter`, `RestfulService` / `RestfulRepository` / `RestfulResource`, `SchemaFields`, `RestfulName` and `DependableBuilder`. The rest of the `dependable` and `schema` helpers stay in their modules |
| `apexdevkit.formatter` | `Formatter` implementations that convert between raw mappings and objects (dataclass, enum, list, alias, pickle) |
| `apexdevkit.error` | `ExistsError`, `DoesNotExistError`, `ForbiddenError` and `ApiError`, mapped to HTTP responses by the builder |
| `apexdevkit.server` | `UvicornServer`, `Sentry` and `LoggingConfig`, configured from environment variables |
| `apexdevkit.testing` | A fluent REST test client (`RestRequest`, `RestDispatcher` and response probes) |
| `apexdevkit.observer` | A small `Publisher` for create, update and delete notifications |

For a file-by-file map of the code, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Usage

### Define an entity

Entities are frozen dataclasses that extend `Entity`, which supplies a generated `id`:

```python
from dataclasses import dataclass

from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Book(Entity):
    title: str
    pages: int
```

### Store it with a repository

All backends implement the same interface (`create`, `read`, `update`, `delete`, iteration,
`len`, `in`). Missing items raise `DoesNotExistError` and duplicates raise `ExistsError`.

```python
from apexdevkit.repository import Database, DatabaseCommand
from apexdevkit.repository.sql import SqlField
from apexdevkit.repository.sqlite import (
    AutoSqliteTable,
    SqliteFileConnector,
    SqliteRepository,
)

db = Database(SqliteFileConnector("books.db"))
db.execute(
    DatabaseCommand(
        "CREATE TABLE IF NOT EXISTS book "
        "(id TEXT PRIMARY KEY, title TEXT NOT NULL, pages INT NOT NULL)"
    )
).fetch_none()

books = SqliteRepository[Book](
    db=db,
    table=AutoSqliteTable()
    .with_name("book")
    .and_a(SqlField("id").as_id())
    .and_a(SqlField("title"))
    .and_a(SqlField("pages"))
    .build(with_a=Book.formatter()),
)

book = books.create(Book(title="Dune", pages=412))
books.read(book.id)
```

`SqliteFileConnector` reads its path from the `DSN` environment variable unless you pass one.
For tests or prototypes, use `InMemoryRepository[Book]()` instead. See `tests/repository/` for
field options such as parents, fixed values and composite ids.

### Use SQL Server

`MsSqlRepository` takes the same table description, with a schema and table name, and talks to
SQL Server through `pymssql`:

```python
from apexdevkit.repository import MsSqlRepository
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField

books = MsSqlRepository[Book](
    table=AutoMsSqlTable()
    .with_schema("library")
    .with_table("book")
    .and_a(SqlField("id").as_id())
    .and_a(SqlField("title"))
    .and_a(SqlField("pages"))
    .build(with_a=Book.formatter()),
)

book = books.create(Book(title="Dune", pages=412))
books.read(book.id)
```

By default the connection comes from the `DB_HOST`, `DB_USER`, `DB_PASSWORD` and `DB_NAME`
environment variables, plus `DB_PORT` (default `1433`). To pass them in code, give the
repository `db=Database(MsSqlConnector(db_host=..., db_user=..., db_password=..., db_name=...))`.
The table must already exist. A duplicate key raises `ExistsError`, and an id that SQL Server
cannot convert (for example a non-UUID for a `UNIQUEIDENTIFIER` column) raises
`DoesNotExistError`. Use `.derive_on_insert()` on a field the database generates, such as an
identity column. `tests/approvals/approved/mssql_*` shows the SQL that gets generated.

### Expose it as a REST API

```python
from pypebbles import JsonDict

from apexdevkit.fastapi import (
    FastApiBuilder,
    RestfulRepository,
    RestfulResource,
    RestfulRouter,
)
from apexdevkit.fastapi.dependable import DependableBuilder
from apexdevkit.fastapi.schema import SchemaFields
from apexdevkit.repository import InMemoryRepository


class BookFields(SchemaFields):
    def readable(self) -> JsonDict:
        return JsonDict().with_a(id=str).and_a(title=str).and_a(pages=int)


dependency = DependableBuilder.from_builder(
    RestfulResource.PreBuilt(
        instance=RestfulRepository(InMemoryRepository[Book]()),
        formatter=Book.formatter(),
    )
)

app = (
    FastApiBuilder()
    .with_title("Library")
    .with_route(
        books=RestfulRouter.named("book")
        .with_fields(BookFields())
        .with_default_dependency(dependency)
        .routes()
        .default()
        .build()
    )
    .build()
)
```

Configure the router with `.named(...)`, `.with_fields(...)`, `.with_default_dependency(...)` and
`.with_tag(...)`, then call `.routes()` to start adding routes. For a resource nested under another,
call `.child_of("parent")` in its place. Fields and the dependency are fixed at that point.

`DependableBuilder.from_builder(...)` gives each request its own shallow copy of the builder. So a
builder may keep values of the request on itself, such as `self.user` and `self.parent_id`. The
objects it holds, such as the repository, are shared by all requests: do not store values of a
request in them. If such an object has to be new for each request, create it inside
`DependableBuilder.from_callable(lambda: ...)`.

`.default()` registers the standard CRUD routes. You can also pick them one at a time with
`.with_create_one()`, `.with_read_one()`, `.with_read_many()`, `.with_update_one()`,
`.with_replace_one()` and `.with_delete_one()`. `.with_read_many()` is `GET /books`: it accepts the
fields of `SchemaFields.queryable()` as optional query parameters (none unless you override it) and
calls `RestfulService.read_many` with the parameters that were sent. Without a filter, that reads
every item through `read_all`; to filter, override `read_many`. Adding any route twice raises `ValueError`, such as
`.with_read_one(...)` after `.default()`, because only the first route for a method and path is
ever used.
`.with_sub_resource(...)` mounts a child router.

Responses use a consistent envelope, for example `POST /books` returns status 201 with:

```json
{"status": "success", "code": 201, "data": {"book": {"id": "...", "title": "Dune", "pages": 412}}}
```

Run the app with any ASGI server, or use `UvicornServer` from `apexdevkit.server`. A complete
example with nested resources, users and error cases lives in `tests/appler/`.

### Other helpers

- **Errors:** raise `ExistsError`, `DoesNotExistError` or `ForbiddenError` from a service and
  the API answers with the matching status. `ApiError(code, data)` returns a custom response.
- **Deprecation:** mark old APIs with `apexdevkit.annotation.deprecated(warning=...)`.
- **Server setup:** `Sentry` and `LoggingConfig` read `SENTRY_DSN`, `RELEASE`,
  `SENTRY_TRACE_SAMPLE_RATE`, `SENTRY_PROFILE_SAMPLE_RATE` and `LOGGING_LEVEL`.

## Contributing

### Setup

```shell
git clone <repository-url>
cd apexdevkit
uv sync
```

Use Python 3.13 or later.

### Workflow

1. Branch from `main`. Do not push directly to `main`.
2. Make a small, focused change and add or update tests in the matching folder under `tests/`.
3. Run the checks below. All of them must pass.
4. Open a pull request against `main`. CI runs lint and unit tests on every pull request.

```shell
uv run codex lint        # ruff + mypy, same as CI
uv run codex test unit   # unit tests with coverage, same as CI
uv run codex fix         # auto-fix ruff errors
```

These come from the internal `apexcodexpy` tool, which `uv sync` provides. If you don't
have it, run `ruff check .`, `ruff format --check .`, `mypy .` and `pytest` instead. On Windows,
set `PYTHONUTF8=1` if `codex` fails with a `UnicodeEncodeError` when its output is piped.

### Guidelines

- Add type hints everywhere. mypy runs in strict mode.
- Start modules with `from __future__ import annotations` and put type-only imports under
  `if TYPE_CHECKING:`.
- Follow the existing style: dataclasses (often `frozen=True, kw_only=True`), fluent `with_*`
  builders that return `Self`, and explicit `__all__` exports in each package's `__init__.py`.
- Deprecate public APIs with `@deprecated` instead of removing them.
- Do not use `exec` or `eval` to run text from documentation or data files, not even in tests.
  Keep examples as real, type-checked modules and compare their text instead.
- Some tests are approval tests (`tests/approvals/`), which compare generated SQL and schemas
  with files in `tests/approvals/approved/`. If your change alters that output on purpose,
  review the diff, then run `approve` once and rerun the tests.
- The Python examples in this README are mirrored in `tests/readme_examples/`, which is type-checked
  and tested. When you change an example, change both, or `codex lint` and the tests fail.
- Do not edit `.github/workflows/check_code.yml`, which is generated by apexcodexpy.

### Releases

Merging to `main` does not release. A release is made on demand by publishing a GitHub Release
tagged `vX.Y.Z`, which builds and publishes that version to PyPI (see `RELEASING.md`). The `version`
in `pyproject.toml` is a placeholder (`0.0.0`); the tag is the only version source. A breaking change
gets a new minor or major version, so that users who stay on the current minor are not affected.
