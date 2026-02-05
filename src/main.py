from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI

from webhook import router

load_dotenv()


def create_app() -> FastAPI:
    app = FastAPI(title="Notion Telegram Notifier")
    app.include_router(router)
    @app.get("/health")
    async def health():
        return {"status": "ok"}
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("WEBHOOK_HOST", "0.0.0.0"), port=int(os.getenv("PORT", 8000)))
