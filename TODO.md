# TODO: apexdevkit

Generated from the 2026-12-18 audit (pytest, ruff, mypy, pip-audit, bandit, vulture, deptry, extended ruff, workflow/Dockerfile checks). Verify before acting; nothing here was changed in the code.

## Security
- [ ] bandit: 0 High / 2 Medium (B104, B301). `B104` = binds `0.0.0.0` (fine in containers); `B608` = SQL built from strings, verify inputs are never user-controlled or move to parameters.
- [ ] Git history contains binary/secret-type files: test.sqlite.

## Dependencies
- [ ] Other outdated top-level packages: apexcodexpy 0.8.6->0.9.2, fastapi 0.168.1->0.168.3.

## Quality
- [ ] vulture (80% confidence) reports 3 possibly unused definitions.
- [ ] Baseline 2026-12-18: tests pass (360 passed in 3.67s); ruff and mypy clean.
- [ ] Size: ~4153 source lines, 69 test files (tracked).

## Repo-specific
- [ ] bandit: `B104` (bind-all-interfaces) and `B301` (pickle) in library code; confirm pickle is never fed untrusted data.
- [ ] `test.sqlite` was committed at some point in history; confirm it holds no real data.
- [ ] Keep `docs/consumers/*.md` in sync after each release.
