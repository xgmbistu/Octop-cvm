"""Contract test for the native GET /welcome endpoint."""

from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient

from octop.api.app import build_app


class _Mobile:
    enabled = False


class _Capabilities:
    mobile = _Mobile()


class _Config:
    enable_dashboard = False
    enable_api_docs = False
    cors_origins = None
    capabilities = _Capabilities()


class _Services:
    config: Any = _Config()


class _Server:
    services: Any = _Services()
    user_manager = None


def _client() -> TestClient:
    return TestClient(build_app(_Server()))  # type: ignore[arg-type]


def test_welcome_returns_json_message() -> None:
    resp = _client().get("/welcome")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"message": "welcome"}


def test_welcome_is_public() -> None:
    resp = _client().get("/welcome", headers={})
    assert resp.status_code == 200
    assert resp.json() == {"message": "welcome"}
