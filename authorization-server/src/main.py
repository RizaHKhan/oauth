from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from src.config import settings
from src.logger import setup_logger
from src.routes_oauth2 import router as oauth2_router
from src.routes_ui import router as ui_router

logger = setup_logger(__name__, settings.log_level)

app = FastAPI(
    title="OAuth2 Authorization Server",
    description="Educational OAuth2 Authorization Server implementing the authorization code flow",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret_key,
    session_cookie='auth_session'
)

app.include_router(oauth2_router)
app.include_router(ui_router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "authorization-server",
        "version": "1.0.0"
    }


@app.get("/")
async def home():
    return {
        "message": "OAuth2 Authorization Server",
        "version": "1.0.0",
        "endpoints": {
            "authorize": "/authorize",
            "token": "/token",
            "login": "/login"
        }
    }


@app.on_event("startup")
async def startup_event():
    logger.info("Authorization Server starting up")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Authorization Server shutting down")
