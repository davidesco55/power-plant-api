# main.py

from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="Power Plant API",
    description="API for power plant processing",
    version="1.0.0"
)

app.include_router(
    router,
    prefix="/api/v1",
    tags=["Power Plants"]
)