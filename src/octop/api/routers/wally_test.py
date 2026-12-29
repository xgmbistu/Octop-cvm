"""``POST /api/wally-test`` — authenticated echo endpoint for HTTP-chain checks."""

from __future__ import annotations

import json
import time
from typing import Any

from fastapi import APIRouter, Depends, Request

from octop.api.deps import current_user
from octop.infra.errors import ErrorCode, OctopError

router = APIRouter()

MAX_MESSAGE_LENGTH = 128


def _invalid(reason: str) -> OctopError:
    return OctopError(ErrorCode.WALLY_TEST_INVALID, f"invalid parameter: {reason}")


@router.post("/wally-test", summary="Echo test request")
async def wally_test(request: Request, _user: Any = Depends(current_user)) -> dict[str, Any]:
    """Validate ``message`` (non-blank string, <= 128 chars) and echo it back trimmed."""
    try:
        payload = json.loads(await request.body())
    except (ValueError, UnicodeDecodeError):
        raise _invalid("body must be valid JSON") from None
    if not isinstance(payload, dict):
        raise _invalid("body must be a JSON object")
    message = payload.get("message")
    if message is None:
        raise _invalid("message is required")
    if not isinstance(message, str):
        raise _invalid("message must be a string")
    message = message.strip()
    if not message:
        raise _invalid("message must not be blank")
    if len(message) > MAX_MESSAGE_LENGTH:
        raise _invalid(f"message must be at most {MAX_MESSAGE_LENGTH} characters")
    return {"echo": message, "timestamp": int(time.time())}
