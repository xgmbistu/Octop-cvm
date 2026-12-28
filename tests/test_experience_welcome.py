"""Contract test for the native, unauthenticated GET /welcome route."""

from __future__ import annotations

import sys
from pathlib import Path

# Make the src-layout ``octop`` package importable even when PYTHONPATH is not exported.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi.testclient import TestClient  # noqa: E402
from octop.welcome import create_app  # noqa: E402


def test_welcome_returns_json_without_auth() -> None:
    with TestClient(create_app()) as client:
        resp = client.get("/welcome")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/json")
    assert resp.json() == {"message": "welcome"}


def test_welcome_ignores_bogus_credentials() -> None:
    with TestClient(create_app()) as client:
        resp = client.get(
            "/welcome",
            headers={"Authorization": "Bearer not-a-real-token"},
        )
    assert resp.status_code == 200
    assert resp.json() == {"message": "welcome"}
