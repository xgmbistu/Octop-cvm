"""Integration tests for ``POST /api/wally-test``."""

from __future__ import annotations

import httpx
import pytest

from octop.infra.server import OctopServer

Env = tuple[httpx.AsyncClient, OctopServer, dict[str, str]]


async def test_wally_test_echoes_message(env: Env) -> None:
    client, _srv, auth = env
    r = await client.post("/api/wally-test", json={"message": "  hello "}, headers=auth)
    assert r.status_code == 200
    body = r.json()
    assert body["echo"] == "hello"
    assert isinstance(body["timestamp"], int)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"message": ""},
        {"message": "   "},
        {"message": "a" * 129},
        {"message": 123},
        ["message"],
    ],
)
async def test_wally_test_rejects_invalid_message(env: Env, payload: object) -> None:
    client, _srv, auth = env
    r = await client.post("/api/wally-test", json=payload, headers=auth)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "WALLY_TEST_INVALID"


async def test_wally_test_rejects_bad_json(env: Env) -> None:
    client, _srv, auth = env
    r = await client.post(
        "/api/wally-test",
        content=b"{bad json",
        headers={**auth, "Content-Type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "WALLY_TEST_INVALID"


async def test_wally_test_max_length_ok(env: Env) -> None:
    client, _srv, auth = env
    r = await client.post("/api/wally-test", json={"message": "a" * 128}, headers=auth)
    assert r.status_code == 200


async def test_wally_test_wrong_method(env: Env) -> None:
    client, _srv, auth = env
    r = await client.delete("/api/wally-test", headers=auth)
    assert r.status_code == 405


async def test_wally_test_requires_auth(env: Env) -> None:
    client, _srv, _auth = env
    r = await client.post("/api/wally-test", json={"message": "hi"})
    assert r.status_code == 401
