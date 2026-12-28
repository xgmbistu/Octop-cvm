# Wally test

## Purpose and implementation

`GET /api/wally-test` is a public, stateless HTTP echo probe for call-chain verification.
Handler: `src/octop/api/routers/wally_test.py`; mounted in `src/octop/api/app.py`
under the existing `/api` prefix and tagged `health`.

## Request

| Field | Type | Required / default | Constraints / meaning |
|---|---|---|---|
| `name` | query string | required | 1–64 characters from `[A-Za-z0-9_-]` after URL decoding |

## Response and errors

Success is `200 OK` with `{"echo": "<name>", "timestamp": "<RFC3339 UTC>"}`.
Missing or invalid `name` returns `400 Bad Request` using the standard error envelope:
`{"error": {"code": "INVALID_PARAMETER", "message": "invalid parameter: name must be 1-64 chars of [A-Za-z0-9_-]", "details": {"detail": "name must be 1-64 chars of [A-Za-z0-9_-]"}}}`.
Unsupported methods return `405 Method Not Allowed`. The route is public (JWT and
pre-setup lockdown share the same allowance as `/api/health`).

## Execution and dependencies

No database, cache, downstream calls, or side effects. Idempotent; `timestamp` reflects
server time when the request is handled. No custom request-id middleware exists in Octop;
standard gateway/proxy headers pass through unchanged.

## Verification

Unit/API tests: `tests/unit/api/test_wally_test.py` cover success, length boundaries (1/64),
missing/empty/65-character/invalid-character/Unicode names, auth-free access, and `405`.
Last verified on 2026-12-28: 10 passed, 100% line/branch coverage on the router.
