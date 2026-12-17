# apexdevkit architecture

Roughly 3.7k lines in `apexdevkit/`. Two halves: a **REST layer** (`fastapi/`) and a **repository
layer** (`repository/`), joined by `Formatter`s and `Entity`. This map was written by reading the
code. If you change structure, update it.

`fastapi/router.py` and everything in `repository/sql/` also carry docstrings that say what each
class does, which routes `RestfulRouter` adds, and what each `SqlField` role means. Read them
before the code, and update them when behavior changes.

## Core concepts

- **`Entity`** (`repository/core/interface.py`): frozen dataclass with `id` (uuid str) and
  `idempotency_id`. Subclass it for domain objects. `Entity.load(raw)` / `.formatter()` use
  `DataclassFormatter`.
- **`Repository[T]`** (Protocol, also a `Collection`): `create/read/update/delete`, plus iteration,
  `len` and `in`. `BatchRepository` adds `load/prune/renew`.
- **`Formatter[Source, Target]`** (`formatter.py`): `load` (raw -> object) and `dump` (object -> raw).
  Implementations: `DataclassFormatter`, `AliasFormatter` and `AliasMapping`, `ListFormatter`,
  `EnumFormatter`, `PickleFormatter`, `PreSetFormatter`, `NoFormatter`.
- **Errors** (`error.py`): `ExistsError` (fluent `.with_duplicate(criteria)`, `.fire()`),
  `DoesNotExistError`, `ForbiddenError`, `ApiError(code, data)`. `FastApiBuilder.build()` maps
  `ApiError` to a JSON response.

## repository/

| Path | Role |
|---|---|
| `core/interface.py` | `Entity`, `Repository`, `BatchRepository` protocols |
| `core/decorator.py` | `NoRepository` (raises NotImplementedError), `RepositoryDecorator` (delegates to `inner`), `BruteForceBatch` (batch ops built on single ops) |
| `core/database.py` | `Database(connector)`, `DatabaseCommand(value, payload)`; `.execute(cmd).fetch_none/one/all()`; `Connector`, `Connection`, `Cursor` protocols |
| `core/mixin.py` | `ContainsMixin` (`__contains__` via iteration) |
| `in_memory/` | `InMemoryRepository`, `InMemoryByteStore` / `KeyValueStore`, `CacheMixin` |
| `sql/` | Backend-neutral SQL building. `SqlRepository(table, db)` talks to a `SqlTable` which returns `DatabaseCommand`s. `AutoSqlTable` builds commands from `SqlFieldSet` (`field.py`), `SqlTemplate`, `statements.py` (where/clause/compile), `filters.py`, `operations.py` (`SqlAnd`/`SqlOr`), `placeholders.py`, `target.py` |
| `sqlite/` | `SqliteRepository`, table, template, placeholders, `AutoSqliteTable`, `SqliteFileConnector` (file-based only) |
| `mssql/` | `MsSqlRepository`, table (parent/user/db-generated id variants), template, placeholders, `pymssql` connector |

Flow: `Repository.create(item)` -> `SqlTable.insert(item)` -> `DatabaseCommand` ->
`Database.execute(...).fetch_*()` -> `Connector.connect()` -> cursor.
Adding a backend means a `Connector`, a `SqlTemplate`, placeholders and a table, then a thin
`*Repository`. Mirror `sqlite/`, the smallest.

## fastapi/

| File | Role |
|---|---|
| `builder.py` | `FastApiBuilder`: fluent app setup (`with_title/with_route(s)/with_mounted/with_swagger`, CORS applicator, `ApiError` handler) |
| `router.py` | Two phases. `RestfulRouter` configures a resource (`named`, `with_fields`, `with_default_dependency`, `with_tag`); `routes()` or `child_of(parent)` then returns `RestfulRoutes`, the frozen builder that adds routes. The configuration builds the `RestfulSchema` itself (a top-level and a nested resource differ only in the model-name prefix) and hands it to `RestfulRoutes` with the default dependency, so changing the configuration afterwards does not affect routes already being added. `RestfulRoutes` holds all `with_*` route methods; it resolves the dependency and adds each route described by `crud.py` through the wrappers in `routes.py` |
| `crud.py` | `CrudRoutes` describes the seven CRUD routes of a resource (path, methods, status, responses, summary) as `CrudRoute` values and adds nothing to a router, so it is tested without one. `RoutingName` groups what routing needs from a `RestfulName`: `id_alias`, `item_path`, `endpoints` |
| `routes.py` | One concern per class, each wraps another: `PlainRoutes` (adds to the `APIRouter`), `UniqueRoutes` (rejects a second route for a method and path), `HiddenUnderscoreRoutes` (also serves `-` paths with `_`). Callers never see them |
| `service.py` | `RestfulService` / `RestfulRepository` / `RestfulResource` (resource = service + formatter, with a `Builder`). `RestfulService` is what a user implements: every method takes its arguments positionally (`item`, `item_id`) and the type is documented. `RestfulResource` is what the endpoints call; it formats, and does the read-merge-write of a partial update |
| `endpoints.py` | `RestfulEndpoints`: the actual route handlers (mypy-excluded) |
| `dependable.py` | `DependableBuilder`, `ServiceDependency`, `ParentDependency`, `UserDependency` (mypy-excluded) |
| `schema.py` | `RestfulSchema` (the OpenAPI models of a resource, each built once on first use), `Schema`, `SchemaFields` (what a resource reads, writes, edits and can be queried by, `queryable()`) for OpenAPI models, and `EmptyFields`, which a router uses until `with_fields` is called. `CrudRoutes` builds the body dependencies from its models |
| `response.py`, `name.py` | `RestfulResponse` and `RestfulName` (`as_plural` naming) |

## Top-level helpers

- `server.py`: `UvicornServer` (`from_env` loads `.env` via `pypebbles.Environment`), `Sentry`,
  `LoggingConfig`.
- `testing.py`: `RestRequest`, `RestResponse`, `RestDispatcher`, `StatusProbe`, `ResponseProbe`.
  A fluent HTTP test client for FastAPI apps (built on `pypebbles.http`).
- `observer.py`: `Publisher[T]` and a subscriber protocol with `notify_create/update/delete`.
- `date.py` (`DateTime`), `key_fn.py` (`AttributeKey`), `annotation/deprecate.py` (`deprecated`).
- `apexdevkit/__init__.py` re-exports `APIRouter`, `FastAPI`, `HTTPException`.

## Test map

`tests/fastapi/resource/` (REST resource scenarios: success, exists, does-not-exist, forbidden,
user dependency), `tests/repository/` (in-memory, sqlite, mssql, field/statement units),
`tests/formatter/`, `tests/readme_examples/` with `tests/test_readme.py` (README code, kept in sync
and type-checked), `tests/approvals/` (golden-file SQL/schema output), `tests/appler/` (sample
"apples/prices" app used as a fixture domain; it enables `with_read_many`,
and `tests/fastapi/resource/conftest.py` overrides `read_many` to filter by color). Fake-data
helpers: `tests/forge.py`.

## Consumers

Reports on how real projects use the library live in `docs/consumers/`, one file per project:

- [`delivery`](consumers/delivery.md): FastAPI + SQLite service, migrated from 2.6.5 to 2.9.2.
  Lists which symbols it imports and which it does not.

Before a breaking change, read the reports there to see who depends on the feature and what
the change costs them. Add a report when a project migrates; counts are import occurrences,
not call counts.

## Gotchas

- Version in `pyproject.toml` is bumped by CI after merge, do not touch it. A breaking change is
  the exception: it gets one `poetry version minor` in its own PR (see `CLAUDE.md`).
- FastAPI is not pinned (`fastapi = "*"`), the lockfile has 0.168. There `include_router` stores one
  `_IncludedRouter` object instead of flat routes, so `UniqueRoutes` only sees routes added
  directly to the router. Mounting the same sub-resource twice is not caught.
- `SqlTable` methods raise `NotImplementedError` by default (`# pragma: no cover`), override what
  you need or wrap with `SqlTableDecorator` / `SqlTableWrapper`.
- Approved files under `tests/approvals/approved/` must be updated deliberately when SQL output
  changes.
