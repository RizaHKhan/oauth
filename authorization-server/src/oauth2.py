import secrets
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt
from jose.exceptions import JWTError
from src.config import settings
from src.database import get_db_session
from src.models import OAuth2AuthorizationCode, OAuth2Token, OAuth2Client
from src.logger import setup_logger, log_with_prefix

logger = setup_logger(__name__, settings.log_level)


def generate_authorization_code(
    client_id: str,
    user_id: int,
    redirect_uri: str,
    scope: str,
    code_challenge: Optional[str] = None,
    code_challenge_method: Optional[str] = None
) -> str:
    db = next(get_db_session())
    try:
        code = OAuth2AuthorizationCode.generate_code()
        
        auth_code = OAuth2AuthorizationCode(
            code=code,
            client_id=client_id,
            user_id=user_id,
            redirect_uri=redirect_uri,
            scope=scope,
            code_challenge=code_challenge,
            code_challenge_method=code_challenge_method,
            expires_at=datetime.utcnow() + timedelta(minutes=10)
        )
        
        db.add(auth_code)
        db.commit()
        
        log_with_prefix(
            logger, "INFO", "[AUTHORIZATION_CODE_GENERATED]",
            f"Generated authorization code for client {client_id}",
            client_id=client_id,
            user_id=user_id,
            scope=scope
        )
        
        return code
    finally:
        db.close()


def exchange_code_for_token(
    code: str,
    client_id: str,
    client_secret: str,
    redirect_uri: str,
    code_verifier: Optional[str] = None
) -> Optional[dict]:
    db = next(get_db_session())
    try:
        auth_code = db.query(OAuth2AuthorizationCode).filter(
            OAuth2AuthorizationCode.code == code,
            OAuth2AuthorizationCode.client_id == client_id
        ).first()
        
        if not auth_code:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_EXCHANGE_FAILED]",
                "Authorization code not found",
                code=code[:10] + "...",
                client_id=client_id
            )
            return None
        
        if auth_code.is_expired():
            log_with_prefix(
                logger, "WARNING", "[TOKEN_EXCHANGE_FAILED]",
                "Authorization code expired",
                client_id=client_id
            )
            db.delete(auth_code)
            db.commit()
            return None
        
        if auth_code.redirect_uri != redirect_uri:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_EXCHANGE_FAILED]",
                "Redirect URI mismatch",
                expected=auth_code.redirect_uri,
                received=redirect_uri
            )
            return None
        
        client = db.query(OAuth2Client).filter(
            OAuth2Client.client_id == client_id
        ).first()
        
        if not client or not client.verify_secret(client_secret):
            log_with_prefix(
                logger, "WARNING", "[TOKEN_EXCHANGE_FAILED]",
                "Client authentication failed",
                client_id=client_id
            )
            return None
        
        if auth_code.code_challenge and not auth_code.verify_code_challenge(code_verifier):
            log_with_prefix(
                logger, "WARNING", "[TOKEN_EXCHANGE_FAILED]",
                "PKCE verification failed",
                client_id=client_id
            )
            return None
        
        access_token = create_access_token(
            user_id=auth_code.user_id,
            client_id=client_id,
            scope=auth_code.scope
        )
        
        refresh_token = create_refresh_token(
            user_id=auth_code.user_id,
            client_id=client_id
        )
        
        token_record = OAuth2Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="Bearer",
            scope=auth_code.scope,
            client_id=client_id,
            user_id=auth_code.user_id,
            access_token_expires_at=datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expires_minutes),
            refresh_token_expires_at=datetime.utcnow() + timedelta(days=settings.jwt_refresh_token_expires_days)
        )
        
        db.add(token_record)
        db.delete(auth_code)
        db.commit()
        
        log_with_prefix(
            logger, "INFO", "[TOKEN_ISSUED]",
            f"Access token issued for user {auth_code.user_id}",
            client_id=client_id,
            user_id=auth_code.user_id,
            scope=auth_code.scope
        )
        
        return {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": settings.jwt_access_token_expires_minutes * 60,
            "refresh_token": refresh_token,
            "scope": auth_code.scope
        }
    finally:
        db.close()


def create_access_token(user_id: int, client_id: str, scope: str) -> str:
    payload = {
        "sub": str(user_id),
        "client_id": client_id,
        "scope": scope,
        "exp": datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expires_minutes),
        "iat": datetime.utcnow(),
        "type": "access_token"
    }
    
    token = jwt.encode(payload, settings.jwt_private_key, algorithm=settings.jwt_algorithm)
    return token


def create_refresh_token(user_id: int, client_id: str) -> str:
    payload = {
        "sub": str(user_id),
        "client_id": client_id,
        "exp": datetime.utcnow() + timedelta(days=settings.jwt_refresh_token_expires_days),
        "iat": datetime.utcnow(),
        "type": "refresh_token"
    }
    
    token = jwt.encode(payload, settings.jwt_private_key, algorithm=settings.jwt_algorithm)
    return token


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


def issue_client_credentials_token(
    client_id: str,
    client_secret: str,
    scope: str
) -> Optional[dict]:
    db = next(get_db_session())
    try:
        client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
        
        if not client or not client.verify_secret(client_secret):
            log_with_prefix(
                logger, "WARNING", "[CLIENT_CREDENTIALS_FAILED]",
                "Client authentication failed",
                client_id=client_id
            )
            return None
        
        if not client.check_grant_type("client_credentials"):
            log_with_prefix(
                logger, "WARNING", "[CLIENT_CREDENTIALS_FAILED]",
                "Client not authorized for client_credentials grant",
                client_id=client_id
            )
            return None
        
        access_token = create_client_credentials_token(client_id, scope)
        
        token_record = OAuth2Token(
            access_token=access_token,
            token_type="Bearer",
            scope=scope,
            client_id=client_id,
            user_id=None,
            access_token_expires_at=datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expires_minutes)
        )
        
        db.add(token_record)
        db.commit()
        
        log_with_prefix(
            logger, "INFO", "[CLIENT_CREDENTIALS_TOKEN_ISSUED]",
            "Client credentials token issued",
            client_id=client_id,
            scope=scope
        )
        
        return {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": settings.jwt_access_token_expires_minutes * 60,
            "scope": scope
        }
    finally:
        db.close()


def create_client_credentials_token(client_id: str, scope: str) -> str:
    payload = {
        "client_id": client_id,
        "scope": scope,
        "exp": datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expires_minutes),
        "iat": datetime.utcnow(),
        "type": "access_token"
    }
    
    token = jwt.encode(payload, settings.jwt_private_key, algorithm=settings.jwt_algorithm)
    return token


def refresh_access_token(
    refresh_token: str,
    client_id: str,
    client_secret: str
) -> Optional[dict]:
    db = next(get_db_session())
    try:
        client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
        
        if not client or not client.verify_secret(client_secret):
            log_with_prefix(
                logger, "WARNING", "[REFRESH_TOKEN_FAILED]",
                "Client authentication failed",
                client_id=client_id
            )
            return None
        
        token_record = db.query(OAuth2Token).filter(
            OAuth2Token.refresh_token == refresh_token,
            OAuth2Token.client_id == client_id
        ).first()
        
        if not token_record:
            log_with_prefix(
                logger, "WARNING", "[REFRESH_TOKEN_FAILED]",
                "Refresh token not found",
                client_id=client_id
            )
            return None
        
        if token_record.revoked:
            log_with_prefix(
                logger, "WARNING", "[REFRESH_TOKEN_FAILED]",
                "Refresh token has been revoked",
                client_id=client_id
            )
            return None
        
        if token_record.is_refresh_token_expired():
            log_with_prefix(
                logger, "WARNING", "[REFRESH_TOKEN_FAILED]",
                "Refresh token expired",
                client_id=client_id
            )
            db.delete(token_record)
            db.commit()
            return None
        
        new_access_token = create_access_token(
            user_id=token_record.user_id,
            client_id=client_id,
            scope=token_record.scope
        )
        
        new_refresh_token = create_refresh_token(
            user_id=token_record.user_id,
            client_id=client_id
        )
        
        token_record.access_token = new_access_token
        token_record.refresh_token = new_refresh_token
        token_record.access_token_expires_at = datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expires_minutes)
        token_record.refresh_token_expires_at = datetime.utcnow() + timedelta(days=settings.jwt_refresh_token_expires_days)
        token_record.issued_at = datetime.utcnow()
        
        db.commit()
        
        log_with_prefix(
            logger, "INFO", "[ACCESS_TOKEN_REFRESHED]",
            "Access token refreshed successfully",
            client_id=client_id,
            user_id=token_record.user_id
        )
        
        return {
            "access_token": new_access_token,
            "token_type": "Bearer",
            "expires_in": settings.jwt_access_token_expires_minutes * 60,
            "refresh_token": new_refresh_token,
            "scope": token_record.scope
        }
    finally:
        db.close()
