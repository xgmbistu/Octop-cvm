# 03. Implement + UT + Docs

## Project rules

Read: `.wally/rules/README.md` (directory note only; no extra project rules),
`AGENTS.md` §5/§7/§8, `.wally/versions/3f84e7245abcc75d/core/gates.md`,
`.wally/profiles/project.md`, `.wally/docs/apis/index.md`,
`.wally/versions/3f84e7245abcc75d/core/knowledge.md`.

Applied constraints: keep routers thin and delegate validation/domain response to the
existing `OctopError` envelope; preserve module boundaries; add matching `en`/`zh` backend
error keys and dashboard `apiErrors` keys; keep tests cross-platform; expose public probe
at the same level as `/api/health`; update authoritative API docs.

## Actual changes and Plan deviations

Changes:

- `src/octop/api/routers/wally_test.py`: `GET /api/wally-test` handler, `name` whitelist
  (`1-64` chars of `[A-Za-z0-9_-]`), RFC 3339 UTC timestamp, `WallyTestResponse` model.
- `src/octop/api/app.py`: mount `wally_test.router` under `/api` with existing `health` tag.
- `src/octop/api/deps.py` and `src/octop/api/middleware/setup_lockdown.py`: make
  `/api/wally-test` public alongside `/api/health`.
- `src/octop/infra/errors.py`: append `INVALID_PARAMETER` (`400`), keep existing codes intact.
- `src/octop/i18n/{en,zh}.json`, `dashboard/src/locales/{en,zh}.json`: error messages/keys.
- `src/octop/api/openapi_meta.py`, `docs/api.md`, `.wally/docs/apis/{index,wally-test}.md`:
  public endpoint list and contract documentation.
- `tests/unit/api/test_wally_test.py`: route/contract tests.

Deviations from the prompt plan:

- The branch contained no prior `.wally/plans/*/01-clarify.md`, `02-plan.md`, or `00-overview.md`;
  the prompt-provided technical plan was used as the input without recreating those artifacts.
- Aligned suggested contract with actual baseline conventions: success returns the raw
  `{echo, timestamp}` object; errors use `{"error": {"code", "message", "details"}}`
  (`INVALID_PARAMETER`) instead of the suggested `{code, message, data}` wrapper.
- Endpoint is public like `/api/health` (JWT-exempt and open during pre-setup lockdown) so the
  plan's token-less `curl` examples work; no separate auth system was added.

## Red → Green → Refactor

Environment: Python 3.12.16, dependencies synced via
`uv sync --no-install-package evdev` (system lacks kernel headers for `evdev`).

- Red: `uv run --no-sync pytest tests/unit/api/test_wally_test.py -q`
  → `10 failed` (route absent; requests hit setup/JWT/default handling instead of expected
  `200`/`400`/`405`).
- Green: same command → `10 passed in 9.10s`.
- Resume check (2026-12-28): re-ran `uv run --no-sync pytest tests/unit/api/test_wally_test.py -q`
  on existing working-tree changes → `10 passed in 9.49s`; no further code changes required.
- Refactor: none needed; handler is 21 statements and all branches are exercised.

## UT and incremental coverage

Classification: thin HTTP adapter/validated probe (70% line / 80% branch floor).
Command: `uv run --no-sync pytest tests/unit/api/test_wally_test.py -q --cov=octop.api.routers.wally_test --cov-branch --cov-report=term-missing`
→ `10 passed`; `wally_test.py`: 21 statements, 0 missed, 2 branches, 0 partial, **100%**.
Cases cover success, 1/64 boundaries, missing/empty/65-chars/invalid chars/Unicode,
public access, and `405`. No generated/declarative production code changed.
Full-repo regression/lint/typecheck and the i18n parity test were not executed per the
task's one-test-file budget; backend/dashboard error keys were kept in sync manually.

## Defect regression (when applicable)

Not applicable: new feature, no pre-existing defect baseline.

## Docs

Affected authoritative documents:

- `docs/api.md` — added `/api/wally-test` to public endpoints and route table with contract.
- `.wally/docs/apis/index.md` — added route row and shared conventions.
- `.wally/docs/apis/wally-test.md` — new contract page (request, response, errors, curl-level
  behavior, verification evidence).

No README update: API reference is the authoritative interface document for this repo.

## Incremental CR

Reviewed full working-tree diff (`git diff` + untracked new files). Findings: no blocking code
defect. Checked route mount, JWT/setup exemptions, error localization/interpolation, OpenAPI
metadata, docs consistency, and test isolation. Residual risk: full `make all` and frontend
build were not run in this scoped implementation step; JSON locale changes are source-only
until the later verification/build step.

## Completion conclusion

- TDD/UT: **Passed** (Red 10 failed → Green 10 passed; 100% incremental router coverage).
- Docs: **Passed** (API docs updated; contract page added).
- CR: **Passed** with residual verification boundary noted above.
- Full repository gates (format/lint/typecheck/full tests): **Unverified** (outside this
  turn's one-test-file budget).
- Deploy/IT: **Not executed** (not part of this turn; implementation ends here).

## Knowledge evidence

Read `.wally/docs/apis/index.md` (template/index), `docs/api.md` head, and verified handler
source `src/octop/api/routers/wally_test.py` + `src/octop/api/app.py`. `.wally/docs/INDEX.md`
and `.wiki-meta.json` are absent in this repository; recorded gap and used Profile API doc
paths (`docs/api.md`, `.wally/docs/apis/`). Source-to-doc mapping:

- route + validation → `docs/api.md`, `.wally/docs/apis/wally-test.md`, `.wally/docs/apis/index.md`
  (updated; verified against handler/tests).
- error code/i18n → backend/dashboard locale keys (updated; manual parity check; parity test
  not run per budget).
