from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from src.config import settings
from src.logger import setup_logger
from src.routes import router

logger = setup_logger(__name__, settings.log_level)

app = FastAPI(
    title="OAuth2 Demo Client Application",
    description="Demo application showcasing OAuth2 authorization code flow",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware, 
    secret_key=settings.session_secret_key,
    same_site='lax',
    https_only=False,
    session_cookie='client_session'
)

app.include_router(router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "client-app",
        "version": "1.0.0"
    }


@app.on_event("startup")
async def startup_event():
    logger.info("Client Application starting up")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Client Application shutting down")
