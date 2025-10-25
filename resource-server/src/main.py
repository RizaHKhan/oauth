from fastapi import FastAPI
from src.config import settings
from src.logger import setup_logger
from src.routes import router as api_router

logger = setup_logger(__name__, settings.log_level)

app = FastAPI(
    title="OAuth2 Resource Server",
    description="Protected resource server requiring OAuth2 access tokens",
    version="1.0.0"
)

app.include_router(api_router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "resource-server",
        "version": "1.0.0"
    }


@app.on_event("startup")
async def startup_event():
    logger.info("Resource Server starting up")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Resource Server shutting down")
