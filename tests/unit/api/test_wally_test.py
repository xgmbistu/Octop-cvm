"""Tests for the public wally-test HTTP endpoint."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import httpx
import pytest
from tests.support.app import ensure_control_plane_bound, write_octop_config

from octop.api.app import build_app
from octop.infra.server import OctopServer


@pytest.fixture
async def client(tmp_path: Path):
    write_octop_config(tmp_path, enable_dashboard=False)
    srv = OctopServer(home=tmp_path)
    await srv.start()
    await ensure_control_plane_bound(srv)
    app = build_app(srv)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as c:
        yield c
    await srv.stop()


async def test_wally_test_returns_echo_and_rfc3339_timestamp(client: httpx.AsyncClient) -> None:
    r = await client.get("/api/wally-test", params={"name": "wally"})
    assert r.status_code == 200
    body = r.json()
    assert body["echo"] == "wally"
    timestamp = body["timestamp"]
    assert timestamp.endswith("Z")
    datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


@pytest.mark.parametrize(
    "name",
    ["a", "a" * 64, "ABC_123-xyz"],
)
async def test_wally_test_accepts_valid_boundaries(
    client: httpx.AsyncClient, name: str
) -> None:
    r = await client.get("/api/wally-test", params={"name": name})
    assert r.status_code == 200
    assert r.json()["echo"] == name


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"name": ""},
        {"name": "a" * 65},
        {"name": "bad name!"},
        {"name": "中文"},
    ],
)
async def test_wally_test_rejects_invalid_name(
    client: httpx.AsyncClient, params: dict[str, str]
) -> None:
    r = await client.get(
        "/api/wally-test", params=params, headers={"Accept-Language": "en"}
    )
    assert r.status_code == 400
    body = r.json()
    assert body["error"]["code"] == "INVALID_PARAMETER"
    assert body["error"]["message"] == (
        "invalid parameter: name must be 1-64 chars of [A-Za-z0-9_-]"
    )


async def test_wally_test_rejects_unsupported_method(client: httpx.AsyncClient) -> None:
    r = await client.post("/api/wally-test", params={"name": "wally"})
    assert r.status_code == 405
