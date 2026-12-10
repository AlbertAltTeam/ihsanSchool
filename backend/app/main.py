from fastapi import FastAPI

import backend.app.db.model_registry
from backend.app.modules.auth.router import router as auth_router


app = FastAPI(
    title="ihsanSchool API",
    description="Система управления школой",
    version="0.1.0",
)

app.include_router(auth_router)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "application": "ihsanSchool",
    }
