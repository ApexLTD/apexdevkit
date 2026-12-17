# apexdevkit consumer report: `delivery` (ApexLTD/delivery)

Written 2026-12-17 by the delivery-project session, after migrating 2.6.5 -> 2.9.2 (PR #669,
merged as `f04434a`). Audience: the session/maintainer working on `D:\ApexProjects\apexdevkit`.

## About this report
Corrected 2026-12-17 after the apexdevkit session's review (see "Corrections" at the end).
The usage table counts *import occurrences* (AST scan of `from apexdevkit... import X`, 129 rows);
the router-chain and "Other" sections are *call counts* from grep. Scope: 25 source files and
19 test files import apexdevkit. Use it before any breaking change: it shows which features a
real consumer depends on.

## What delivery uses apexdevkit for
A small FastAPI + SQLite service (4 resources: product, price, remainder, branch; ~3.5k LOC).
Use cases:
1. **REST CRUD via the router chain** for 4 top-level resources plus 2 nested
   (`branch/{id}/price`, `branch/{id}/remainder`, read-only), and a mounted sub-app
   (Bolt plugin admin with its own `RestfulRouter`).
2. **Repository abstraction with swappable backends**: `InMemoryRepository` (tests/default) and
   `SqliteRepository` + `AutoSqliteTable` (prod), wrapped in `BruteForceBatch` for batch `load`/`renew`.
3. **Observer/Publisher** as the domain event bus: services extend `Publisher`, observers extend
   `Subscriber` (create fan-out of price/remainder rows; push updates to Bolt).
4. **MSSQL read-only source**: `Database(MsSqlConnector())` + `DatabaseCommand` for stored procs
   and a table-valued function (ERP sync).
5. **Entity + DataclassFormatter** for (de)serialisation, used by REST, SQLite and domain `load`.
6. **Server bootstrap**: `UvicornServer.from_env().before_run(migrate).run(app)`.
7. **Testing**: `RestRequest`/`RestTransport` for HTTP tests, `RestfulName` to build URLs.

## Usage statistics (src = `delivery/`, tests = `tests/`)
| Symbol | src | tests |
|---|---:|---:|
| formatter.DataclassFormatter | 9 | 0 |
| repository.Repository | 7 | 2 |
| repository.Entity | 5 | 0 |
| fastapi.schema.SchemaFields | 5 | 0 |
| observer.Publisher | 4 | 0 |
| repository.core.interface.BatchRepository (deep import) | 4 | 0 |
| fastapi.RestfulResource | 4 | 0 |
| repository.Database | 4 | 1 |
| observer.Subscriber | 3 | 0 |
| repository.InMemoryRepository | 3 | 1 |
| fastapi.RestfulService (3 via package + 1 via `fastapi.service`) | 4 | 0 |
| repository.DatabaseCommand | 3 | 0 |
| formatter.PreSetFormatter | 2 | 4 |
| error.ForbiddenError / DoesNotExistError | 2 / 1 | 0 / 5 |
| error.ExistsError | 0 | 6 |
| fastapi.FastApiBuilder, DependableBuilder, key_fn.AttributeKey, BruteForceBatch, CacheMixin, SqliteRepository, SqlField, AutoSqliteTable | 2 each | SqliteRepository 4, CacheMixin 1 |
| fastapi.RestfulRouter | 2 | 0 |
| fastapi.RestfulRepository, name.RestfulName, server.UvicornServer, mssql.MsSqlConnector, sql.SqlTable, formatter.Formatter | 1 each | RestfulName 7 |
| testing.RestRequest / RestTransport | 0 | 7 / 7 |

Totals: 30 distinct names (32 `module.name` pairs; `RestfulRouter` and `RestfulService` appear under two paths) from 16 modules in src; 11 symbols from 6 modules in tests.

### Router chain (config.py + bolt factory), call counts
`build` 10, `with_fields` 7, `with_default_dependency` 7, `with_read_many` 7 (two with
`is_documented=False`), `routes` 5, `with_create_one` 5, `with_read_one` 5, `with_update_one` 2,
`child_of` 2, `with_sub_resource` 2, `with_delete_one` 1; `FastApiBuilder`: `with_route` 2,
`with_title/description/version` 2 each, `with_mounted` 1. Dependencies: `RestfulResource.PreBuilt`
(top-level) and a custom `RestfulResource.Builder` subclass with `with_parent` (nested).
### Other
`AutoSqliteTable.with_name` 5, `SqlField(...).and_a` 30 (`as_id()`, `composite()`), observer
hooks `on_create` 8 / `on_delete` 2 / `on_change` 2, `notify_*` 6, `attach` 4,
`repository.load/renew` (batch) 15 / 2.

## NOT used (safe-to-change surface for this consumer)
`SchemaFields.queryable()` / filters, `with_replace_one`, `with_tag`, `id_alias`, `item_path`,
`RestfulSchema` built directly, `RouterWithHiddenUnderscoreRoutes`, `executemany`,
`MsSqlValuePlaceholder`, `SqlOperation`/`SqlAnd`/`SqlOr`, `TableWithUser`, MSSQL *writes*, `default()`
(delivery lists routes explicitly), explicit `plural=` (always auto-derived).

## Migration experience 2.6.5 -> 2.9.2 (feedback for the library)
- Needed code changes: `.routes()` insertion; `with_read_all`->`with_read_many`; `child_of` moved after
  `with_default_dependency`; `with_data({...})`->`with_data(**{...})`; `read_one`/`delete_one` param
  `item_id` (only a `*, with_id` override truly broke); 204 tests green afterwards.
- OpenAPI diff was exactly 5 summaries "Read All"->"Read Many"; routes, plurals and SQL unchanged
  (all four plurals are regular words).
- The migration prompt's pitfalls were accurate. Not hit: duplicate routes, `read_many(query)` KeyError,
  `Entity.make/load/formatter` clash. 7 Entity subclasses (Branch, Price, PriceUpdate, Product,
  Remainder, RemainderUpdate, BoltBranch) override `make` and `load` with parameters identical to
  the library's (`make(cls, using)`, `load(cls, raw)`); only the return type is narrowed from `Self`,
  which is why mypy strict passes. `BoltRegion` defines the same pair but is a plain dataclass.
  Caveat: `Price.load` builds a custom `DataclassFormatter` (nested `Amount`, `UnitType`) and does
  not override `formatter()`, so library code calling `cls.formatter()` on it would skip that
  customisation. Delivery never does (REST passes `DataclassFormatter(X)` explicitly).
- Footgun: forgetting `with_fields` no longer fails (prompt pitfall 9); delivery has no guard. A guard that raises for item routes without
  `with_fields` would NOT fire in delivery: all 7 routers (4 top-level, 2 nested, 1 Bolt) call
  `with_fields` before `.routes()`/`.child_of()` and each has item routes.
- `pip check` reports the *installed* project metadata (`apexdevkit==2.6.*`) until reinstall; harmless.
- Consumer-side finding unrelated to the library: two approval tests had no `.verify()` call
  (pytest-apex 0.4 `ApprovalCase.json().mapping(...)` returns a verifier and asserts nothing until
  `.verify()`). Consider making the unverified builder fail/warn on garbage collection, or document
  it loudly in pytest-apex.
- Suggestion: import paths are inconsistent. Deep-only imports (not in any package `__all__`),
  source/tests: `fastapi.name.RestfulName` 1/7, `fastapi.schema.SchemaFields` 5/0,
  `fastapi.dependable.DependableBuilder` 2/0, `repository.core.interface.BatchRepository` 4/0
  (all under `TYPE_CHECKING`), plus backend-specific `repository.sql.SqlField` 2, `SqlTable` 1,
  `repository.sqlite.AutoSqliteTable` 2, `repository.mssql.MsSqlConnector` 1. Re-exporting the
  first four would remove most deep imports here. Symbols imported from both a package and a
  submodule: `RestfulRouter` (package in `runner/config.py`, `.router` in the Bolt factory),
  `RestfulService` (3 package, 1 `.service`), `SqliteRepository` (2 package in src, 4 `.sqlite` in tests).
- Error message: `.with_create_one()` before `.routes()` raises a bare
  `AttributeError: 'RestfulRouter' object has no attribute 'with_create_one'`. A `__getattr__` hint
  ("call `.routes()` or `.child_of(...)` first") would help 2.6 consumers.
- Undocumented contract: `RestfulResource.Builder.with_parent` (delivery subclasses it for the
  nested price/remainder routes and reads `self.parent_id` after `super().with_parent(...)`).
- `RestfulService.read_all` remains the override point for unfiltered lists (default `read_many`
  delegates to it); a README line would stop people deleting it.

## Corrections (2026-12-17)
Earlier version claimed delivery's `make`/`load` overrides had "different signatures" (wrong, see
above), that `BatchRepository` was the only deep import (wrong, see table), and counted
`RestfulService` as 3 (4 with the `.service` path) and 32 distinct symbols (30 by name).
