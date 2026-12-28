"""Native welcome route, shared by the full app and the lightweight serve entry."""

from __future__ import annotations

from fastapi import APIRouter, FastAPI

router = APIRouter()


@router.get("/welcome", include_in_schema=False)
async def welcome() -> dict[str, str]:
    return {"message": "welcome"}


def create_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)
    return app


app = create_app()
