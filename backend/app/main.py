from fastapi import FastAPI

app = FastAPI(
    title="ihsanSchool API",
    description="Система управления школой",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "application": "ihsanSchool",
    }
