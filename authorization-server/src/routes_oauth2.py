from fastapi import APIRouter, Request, Form, HTTPException, Query, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from urllib.parse import urlencode
from src.database import get_db_session
from src.models import OAuth2Client, User, OAuth2Token
from src.oauth2 import generate_authorization_code, exchange_code_for_token, issue_client_credentials_token, refresh_access_token
from src.logger import setup_logger, log_with_prefix
from src.config import settings

logger = setup_logger(__name__, settings.log_level)

router = APIRouter()


@router.get("/authorize")
async def authorize(
    request: Request,
    response_type: str = Query(...),
    client_id: str = Query(...),
    redirect_uri: str = Query(...),
    scope: str = Query(default=""),
    state: str = Query(default=""),
    code_challenge: str = Query(default=None),
    code_challenge_method: str = Query(default=None),
    db: Session = Depends(get_db_session)
):
    log_with_prefix(
        logger, "INFO", "[OAUTH2_FLOW]",
        "Authorization request received",
        client_id=client_id,
        response_type=response_type,
        scope=scope
    )
    
    if response_type != "code":
        log_with_prefix(
            logger, "WARNING", "[OAUTH2_ERROR]",
            "Unsupported response_type",
            response_type=response_type
        )
        return JSONResponse(
            status_code=400,
            content={"error": "unsupported_response_type", "error_description": "Only 'code' response type is supported"}
        )
    
    client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
    if not client:
        log_with_prefix(
            logger, "WARNING", "[OAUTH2_ERROR]",
            "Client not found",
            client_id=client_id
        )
        return JSONResponse(
            status_code=400,
            content={"error": "invalid_client", "error_description": "Client not found"}
        )
    
    if redirect_uri not in client.redirect_uris:
        log_with_prefix(
            logger, "WARNING", "[OAUTH2_ERROR]",
            "Invalid redirect_uri",
            client_id=client_id,
            redirect_uri=redirect_uri
        )
        return JSONResponse(
            status_code=400,
            content={"error": "invalid_request", "error_description": "Invalid redirect_uri"}
        )
    
    user_id = request.session.get("user_id")
    
    if not user_id:
        login_params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": scope,
            "state": state,
            "response_type": response_type
        }
        if code_challenge:
            login_params["code_challenge"] = code_challenge
            login_params["code_challenge_method"] = code_challenge_method
        
        login_url = f"/login?{urlencode(login_params)}"
        
        log_with_prefix(
            logger, "INFO", "[OAUTH2_FLOW]",
            "User not authenticated, redirecting to login",
            client_id=client_id
        )
        
        return RedirectResponse(url=login_url, status_code=303)
    
    consent_params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "state": state,
        "response_type": response_type
    }
    if code_challenge:
        consent_params["code_challenge"] = code_challenge
        consent_params["code_challenge_method"] = code_challenge_method
    
    consent_url = f"/consent?{urlencode(consent_params)}"
    
    log_with_prefix(
        logger, "INFO", "[OAUTH2_FLOW]",
        "User authenticated, redirecting to consent",
        client_id=client_id,
        user_id=user_id
    )
    
    return RedirectResponse(url=consent_url, status_code=303)


@router.post("/token")
async def token(
    grant_type: str = Form(...),
    code: str = Form(default=None),
    redirect_uri: str = Form(default=None),
    client_id: str = Form(...),
    client_secret: str = Form(...),
    code_verifier: str = Form(default=None),
    refresh_token: str = Form(default=None),
    scope: str = Form(default=""),
    db: Session = Depends(get_db_session)
):
    log_with_prefix(
        logger, "INFO", "[TOKEN_REQUEST]",
        "Token request received",
        client_id=client_id,
        grant_type=grant_type
    )
    
    if grant_type == "authorization_code":
        if not code or not redirect_uri:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_ERROR]",
                "Missing required parameters for authorization_code grant"
            )
            return JSONResponse(
                status_code=400,
                content={"error": "invalid_request", "error_description": "Missing code or redirect_uri"}
            )
        
        token_data = exchange_code_for_token(
            code=code,
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            code_verifier=code_verifier
        )
        
        if not token_data:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_ERROR]",
                "Token exchange failed",
                client_id=client_id
            )
            return JSONResponse(
                status_code=400,
                content={"error": "invalid_grant"}
            )
        
        return JSONResponse(content=token_data)
    
    elif grant_type == "client_credentials":
        token_data = issue_client_credentials_token(
            client_id=client_id,
            client_secret=client_secret,
            scope=scope
        )
        
        if not token_data:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_ERROR]",
                "Client credentials grant failed",
                client_id=client_id
            )
            return JSONResponse(
                status_code=400,
                content={"error": "invalid_client"}
            )
        
        return JSONResponse(content=token_data)
    
    elif grant_type == "refresh_token":
        if not refresh_token:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_ERROR]",
                "Missing refresh_token parameter"
            )
            return JSONResponse(
                status_code=400,
                content={"error": "invalid_request", "error_description": "Missing refresh_token"}
            )
        
        token_data = refresh_access_token(
            refresh_token=refresh_token,
            client_id=client_id,
            client_secret=client_secret
        )
        
        if not token_data:
            log_with_prefix(
                logger, "WARNING", "[TOKEN_ERROR]",
                "Refresh token grant failed",
                client_id=client_id
            )
            return JSONResponse(
                status_code=400,
                content={"error": "invalid_grant"}
            )
        
        return JSONResponse(content=token_data)
    
    else:
        log_with_prefix(
            logger, "WARNING", "[TOKEN_ERROR]",
            "Unsupported grant_type",
            grant_type=grant_type
        )
        return JSONResponse(
            status_code=400,
            content={"error": "unsupported_grant_type"}
        )


@router.post("/oauth/introspect")
async def introspect(
    token: str = Form(...),
    token_type_hint: str = Form(default=None),
    client_id: str = Form(...),
    client_secret: str = Form(...),
    db: Session = Depends(get_db_session)
):
    log_with_prefix(
        logger, "INFO", "[INTROSPECT_REQUEST]",
        "Token introspection request received",
        client_id=client_id
    )
    
    client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
    if not client or not client.verify_secret(client_secret):
        log_with_prefix(
            logger, "WARNING", "[INTROSPECT_ERROR]",
            "Client authentication failed",
            client_id=client_id
        )
        return JSONResponse(
            status_code=401,
            content={"error": "invalid_client"}
        )
    
    token_record = db.query(OAuth2Token).filter(OAuth2Token.access_token == token).first()
    
    if not token_record or token_record.revoked or token_record.is_access_token_expired():
        log_with_prefix(
            logger, "INFO", "[INTROSPECT_RESULT]",
            "Token is inactive",
            client_id=client_id
        )
        return JSONResponse(content={"active": False})
    
    user = db.query(User).filter(User.id == token_record.user_id).first()
    
    response = {
        "active": True,
        "scope": token_record.scope,
        "client_id": token_record.client_id,
        "username": user.username if user else None,
        "token_type": token_record.token_type,
        "exp": int(token_record.access_token_expires_at.timestamp()),
        "iat": int(token_record.issued_at.timestamp()),
        "sub": str(token_record.user_id) if token_record.user_id else None
    }
    
    log_with_prefix(
        logger, "INFO", "[INTROSPECT_RESULT]",
        "Token is active",
        client_id=client_id,
        scope=token_record.scope
    )
    
    return JSONResponse(content=response)


@router.post("/oauth/revoke")
async def revoke(
    token: str = Form(...),
    token_type_hint: str = Form(default=None),
    client_id: str = Form(...),
    client_secret: str = Form(...),
    db: Session = Depends(get_db_session)
):
    log_with_prefix(
        logger, "INFO", "[REVOKE_REQUEST]",
        "Token revocation request received",
        client_id=client_id
    )
    
    client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
    if not client or not client.verify_secret(client_secret):
        log_with_prefix(
            logger, "WARNING", "[REVOKE_ERROR]",
            "Client authentication failed",
            client_id=client_id
        )
        return JSONResponse(
            status_code=401,
            content={"error": "invalid_client"}
        )
    
    token_record = None
    if token_type_hint == "refresh_token":
        token_record = db.query(OAuth2Token).filter(OAuth2Token.refresh_token == token).first()
    else:
        token_record = db.query(OAuth2Token).filter(OAuth2Token.access_token == token).first()
        if not token_record:
            token_record = db.query(OAuth2Token).filter(OAuth2Token.refresh_token == token).first()
    
    if token_record and token_record.client_id == client_id:
        token_record.revoke()
        db.commit()
        log_with_prefix(
            logger, "INFO", "[TOKEN_REVOKED]",
            "Token successfully revoked",
            client_id=client_id
        )
    else:
        log_with_prefix(
            logger, "INFO", "[REVOKE_RESULT]",
            "Token not found or client mismatch",
            client_id=client_id
        )
    
    return JSONResponse(content={})
