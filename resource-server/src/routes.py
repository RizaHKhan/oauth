from fastapi import APIRouter, Depends
from src.auth import require_auth, require_scope
from src.logger import setup_logger, log_with_prefix
from src.config import settings

logger = setup_logger(__name__, settings.log_level)

router = APIRouter()


@router.get("/api/public")
async def public_endpoint(auth_data: dict = Depends(require_auth)):
    user = auth_data["user"]
    payload = auth_data["payload"]
    
    if user:
        log_with_prefix(
            logger, "INFO", "[API_REQUEST]",
            "Public endpoint accessed by user",
            user_id=user.id,
            username=user.username
        )
        
        return {
            "message": "This is a public endpoint that requires authentication but no specific scopes",
            "user": user.username,
            "scope": payload.get("scope", "")
        }
    else:
        client_id = payload.get("client_id")
        log_with_prefix(
            logger, "INFO", "[API_REQUEST]",
            "Public endpoint accessed by client",
            client_id=client_id
        )
        
        return {
            "message": "This is a public endpoint that requires authentication but no specific scopes",
            "client_id": client_id,
            "scope": payload.get("scope", "")
        }


@router.get("/api/profile")
async def profile_endpoint(auth_data: dict = Depends(require_scope("profile"))):
    user = auth_data["user"]
    
    log_with_prefix(
        logger, "INFO", "[API_REQUEST]",
        "Profile endpoint accessed",
        user_id=user.id,
        username=user.username
    )
    
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat()
    }


@router.get("/api/email")
async def email_endpoint(auth_data: dict = Depends(require_scope("email"))):
    user = auth_data["user"]
    
    log_with_prefix(
        logger, "INFO", "[API_REQUEST]",
        "Email endpoint accessed",
        user_id=user.id,
        username=user.username
    )
    
    return {
        "email": user.email,
        "email_verified": False
    }
