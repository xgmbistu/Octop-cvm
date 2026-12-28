"""Public wally-test endpoint for HTTP call-chain verification."""

from __future__ import annotations

import re
from datetime import UTC, datetime

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from octop.infra.errors import ErrorCode, OctopError

router = APIRouter()

_NAME_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,64}")
_INVALID_NAME_DETAIL = "name must be 1-64 chars of [A-Za-z0-9_-]"


class WallyTestResponse(BaseModel):
    echo: str = Field(description="Echoed `name` query parameter.")
    timestamp: str = Field(description="Server time in RFC 3339 format (UTC).")


def _validate_name(name: str | None) -> str:
    if name is None or _NAME_PATTERN.fullmatch(name) is None:
        raise OctopError(
            ErrorCode.INVALID_PARAMETER,
            f"invalid parameter: {_INVALID_NAME_DETAIL}",
            details={"detail": _INVALID_NAME_DETAIL},
        )
    return name


@router.get(
    "/wally-test",
    summary="Wally test",
    response_model=WallyTestResponse,
    description=(
        "Public liveness/echo probe for HTTP integration verification. "
        "Requires `name` (1-64 characters from `[A-Za-z0-9_-]`)."
    ),
)
async def wally_test(
    name: str | None = Query(
        default=None,
        description="Value to echo back; 1-64 characters from [A-Za-z0-9_-].",
    ),
) -> WallyTestResponse:
    validated = _validate_name(name)
    timestamp = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    return WallyTestResponse(echo=validated, timestamp=timestamp)
