"""Contract tests for the native ``GET /welcome`` route."""

from __future__ import annotations

from types import SimpleNamespace

from fastapi.testclient import TestClient

from octop.api.app import build_app


def _stub_server(*, enable_dashboard: bool) -> SimpleNamespace:
    """Minimal server stub: middlewares only touch it for ``/api/*`` paths."""
    cfg = SimpleNamespace(
        enable_dashboard=enable_dashboard,
        enable_api_docs=False,
        cors_origins=[],
        capabilities=SimpleNamespace(mobile=SimpleNamespace(enabled=False)),
    )
    return SimpleNamespace(services=SimpleNamespace(config=cfg))


def _client(*, enable_dashboard: bool) -> TestClient:
    return TestClient(build_app(_stub_server(enable_dashboard=enable_dashboard)))


def test_welcome_returns_exact_json_without_auth() -> None:
    with _client(enable_dashboard=False) as client:
        resp = client.get("/welcome")

    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"message": "welcome"}


def test_welcome_wins_over_dashboard_catch_all() -> None:
    with _client(enable_dashboard=True) as client:
        resp = client.get("/welcome")

    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"message": "welcome"}


def test_welcome_ignores_invalid_token() -> None:
    with _client(enable_dashboard=False) as client:
        resp = client.get("/welcome", headers={"Authorization": "Bearer invalid-token"})

    assert resp.status_code == 200
    assert resp.json() == {"message": "welcome"}


def test_welcome_rejects_post() -> None:
    with _client(enable_dashboard=False) as client:
        resp = client.post("/welcome")

    assert resp.status_code == 405
