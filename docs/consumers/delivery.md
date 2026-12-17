# apexdevkit consumer report: `delivery` (ApexLTD/delivery)

Written 2026-12-17 by the delivery-project session, after migrating 2.6.5 -> 2.9.2 (PR #669,
merged as `f04434a`). Audience: the session/maintainer working on `D:\ApexProjects\apexdevkit`.

## Instruction for the receiving session
Copy this file into the library repo, so it outlives the session, e.g.
`apexdevkit/docs/consumers/delivery.md` (create the folder if needed), and link it from
`docs/ARCHITECTURE.md`. Use it before any breaking change: it shows which features a real
consumer depends on. Counts are *import occurrences* (AST scan of `from apexdevkit... import X`),
not call counts. Scope: 25 source files and 19 test files import apexdevkit.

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
| fastapi.RestfulService | 3 | 0 |
| repository.DatabaseCommand | 3 | 0 |
| formatter.PreSetFormatter | 2 | 4 |
| error.ForbiddenError / DoesNotExistError | 2 / 1 | 0 / 5 |
| error.ExistsError | 0 | 6 |
| fastapi.FastApiBuilder, DependableBuilder, key_fn.AttributeKey, BruteForceBatch, CacheMixin, SqliteRepository, SqlField, AutoSqliteTable | 2 each | SqliteRepository 4, CacheMixin 1 |
| fastapi.RestfulRouter | 2 | 0 |
| fastapi.RestfulRepository, name.RestfulName, server.UvicornServer, mssql.MsSqlConnector, sql.SqlTable, formatter.Formatter | 1 each | RestfulName 7 |
| testing.RestRequest / RestTransport | 0 | 7 / 7 |

Totals: 32 distinct symbols from 16 modules in src; 11 symbols from 6 modules in tests.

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
  `Entity.make/load/formatter` clash. Note: delivery's entities *define* `make`/`load` classmethods
  with their own signatures and mypy-strict + tests still pass on 2.9.2. Worth confirming that is
  intended compatibility rather than luck.
- Footgun: forgetting `with_fields` no longer fails (prompt pitfall 9); delivery has no guard.
- `pip check` reports the *installed* project metadata (`apexdevkit==2.6.*`) until reinstall; harmless.
- Consumer-side finding unrelated to the library: two approval tests had no `.verify()` call
  (pytest-apex 0.4 `ApprovalCase.json().mapping(...)` returns a verifier and asserts nothing until
  `.verify()`). Consider making the unverified builder fail/warn on garbage collection, or document
  it loudly in pytest-apex.
- Suggestion: import paths are inconsistent (`apexdevkit.repository.core.interface.BatchRepository`
  must be deep-imported; `RestfulRouter` importable from two paths). Re-exporting `BatchRepository`
  from `apexdevkit.repository` would remove the only deep import here.
