from typing import Optional
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from jose import jwt
from jose.exceptions import JWTError
from src.config import settings
from src.database import get_db_session
from src.models import User
from src.logger import setup_logger, log_with_prefix

logger = setup_logger(__name__, settings.log_level)


def verify_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.jwt_public_key, algorithms=[settings.jwt_algorithm])
        
        if payload.get("type") != "access_token":
            return None
        
        return payload
    except JWTError:
        return None
    except Exception:
        return None


async def require_auth(authorization: str = Header(None), db: Session = Depends(get_db_session)):
    if not authorization:
        log_with_prefix(
            logger, "WARNING", "[AUTH_FAILED]",
            "Missing Authorization header"
        )
        raise HTTPException(status_code=401, detail="Missing authorization header")
    
    if not authorization.startswith("Bearer "):
        log_with_prefix(
            logger, "WARNING", "[AUTH_FAILED]",
            "Invalid authorization header format"
        )
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization[7:]
    
    payload = verify_access_token(token)
    if not payload:
        log_with_prefix(
            logger, "WARNING", "[AUTH_FAILED]",
            "Invalid or expired token"
        )
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = payload.get("sub")
    user = None
    
    if user_id:
        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user:
            log_with_prefix(
                logger, "WARNING", "[AUTH_FAILED]",
                "User not found",
                user_id=user_id
            )
            raise HTTPException(status_code=401, detail="User not found")
        
        log_with_prefix(
            logger, "INFO", "[AUTH_SUCCESS]",
            "User authenticated",
            user_id=user_id,
            username=user.username
        )
    else:
        client_id = payload.get("client_id")
        log_with_prefix(
            logger, "INFO", "[AUTH_SUCCESS]",
            "Client authenticated (client_credentials)",
            client_id=client_id
        )
    
    return {
        "user": user,
        "payload": payload
    }


def require_scope(required_scope: str):
    async def check_scope(auth_data: dict = Depends(require_auth)):
        scope = auth_data["payload"].get("scope", "")
        scopes = scope.split() if scope else []
        
        if required_scope not in scopes:
            user = auth_data["user"]
            if user:
                log_with_prefix(
                    logger, "WARNING", "[SCOPE_ERROR]",
                    f"Missing required scope: {required_scope}",
                    user_id=user.id,
                    scope=scope
                )
            else:
                client_id = auth_data["payload"].get("client_id")
                log_with_prefix(
                    logger, "WARNING", "[SCOPE_ERROR]",
                    f"Missing required scope: {required_scope}",
                    client_id=client_id,
                    scope=scope
                )
            raise HTTPException(status_code=403, detail=f"Missing required scope: {required_scope}")
        
        return auth_data
    
    return check_scope
