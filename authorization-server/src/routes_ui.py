from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from urllib.parse import urlencode, parse_qs
from src.database import get_db_session
from src.models import OAuth2Client, User
from src.oauth2 import generate_authorization_code
from src.logger import setup_logger, log_with_prefix
from src.config import settings

logger = setup_logger(__name__, settings.log_level)

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/login")
async def login_page(request: Request):
    log_with_prefix(
        logger, "INFO", "[UI]",
        "Login page requested"
    )
    
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "error": request.query_params.get("error")
        }
    )


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db_session)
):
    log_with_prefix(
        logger, "INFO", "[LOGIN_ATTEMPT]",
        f"Login attempt for user: {username}",
        username=username
    )
    
    user = db.query(User).filter(User.username == username).first()
    
    if not user or not user.check_password(password):
        log_with_prefix(
            logger, "WARNING", "[LOGIN_FAILED]",
            "Invalid credentials",
            username=username
        )
        
        query_params = dict(request.query_params)
        query_params["error"] = "Invalid username or password"
        return RedirectResponse(
            url=f"/login?{urlencode(query_params)}",
            status_code=303
        )
    
    if not user.is_active:
        log_with_prefix(
            logger, "WARNING", "[LOGIN_FAILED]",
            "User account is inactive",
            username=username
        )
        
        query_params = dict(request.query_params)
        query_params["error"] = "Account is inactive"
        return RedirectResponse(
            url=f"/login?{urlencode(query_params)}",
            status_code=303
        )
    
    request.session["user_id"] = user.id
    request.session["username"] = user.username
    
    log_with_prefix(
        logger, "INFO", "[LOGIN_SUCCESS]",
        f"User logged in successfully: {username}",
        user_id=user.id,
        username=username
    )
    
    oauth_params = {k: v for k, v in request.query_params.items() if k != "error"}
    
    if oauth_params.get("client_id"):
        return RedirectResponse(
            url=f"/authorize?{urlencode(oauth_params)}",
            status_code=303
        )
    
    return RedirectResponse(url="/", status_code=303)


@router.get("/consent")
async def consent_page(
    request: Request,
    client_id: str,
    redirect_uri: str,
    scope: str = "",
    state: str = "",
    db: Session = Depends(get_db_session)
):
    user_id = request.session.get("user_id")
    
    if not user_id:
        log_with_prefix(
            logger, "WARNING", "[CONSENT_ERROR]",
            "User not authenticated for consent"
        )
        return RedirectResponse(
            url=f"/login?{urlencode(dict(request.query_params))}",
            status_code=303
        )
    
    client = db.query(OAuth2Client).filter(OAuth2Client.client_id == client_id).first()
    
    if not client:
        log_with_prefix(
            logger, "WARNING", "[CONSENT_ERROR]",
            "Client not found",
            client_id=client_id
        )
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": "Invalid client",
                "error_description": "The client application is not recognized."
            }
        )
    
    scopes = scope.split() if scope else []
    
    log_with_prefix(
        logger, "INFO", "[CONSENT_PAGE]",
        "Consent page displayed",
        user_id=user_id,
        client_id=client_id,
        scopes=scopes
    )
    
    return templates.TemplateResponse(
        "consent.html",
        {
            "request": request,
            "client": client,
            "scopes": scopes,
            "redirect_uri": redirect_uri,
            "state": state
        }
    )


@router.post("/consent")
async def consent_approve(
    request: Request,
    action: str = Form(...),
    client_id: str = Form(...),
    redirect_uri: str = Form(...),
    scope: str = Form(default=""),
    state: str = Form(default=""),
    code_challenge: str = Form(default=None),
    code_challenge_method: str = Form(default=None),
    db: Session = Depends(get_db_session)
):
    user_id = request.session.get("user_id")
    
    if not user_id:
        log_with_prefix(
            logger, "WARNING", "[CONSENT_ERROR]",
            "User not authenticated"
        )
        return RedirectResponse(url="/login", status_code=303)
    
    if action == "deny":
        log_with_prefix(
            logger, "INFO", "[CONSENT_DENIED]",
            "User denied consent",
            user_id=user_id,
            client_id=client_id
        )
        
        error_params = {
            "error": "access_denied",
            "error_description": "The user denied the request"
        }
        if state:
            error_params["state"] = state
        
        return RedirectResponse(
            url=f"{redirect_uri}?{urlencode(error_params)}",
            status_code=303
        )
    
    code = generate_authorization_code(
        client_id=client_id,
        user_id=user_id,
        redirect_uri=redirect_uri,
        scope=scope,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method
    )
    
    log_with_prefix(
        logger, "INFO", "[CONSENT_GRANTED]",
        "User granted consent, authorization code generated",
        user_id=user_id,
        client_id=client_id,
        scope=scope
    )
    
    callback_params = {"code": code}
    if state:
        callback_params["state"] = state
    
    return RedirectResponse(
        url=f"{redirect_uri}?{urlencode(callback_params)}",
        status_code=303
    )


@router.post("/logout")
async def logout(request: Request):
    username = request.session.get("username")
    
    request.session.clear()
    
    log_with_prefix(
        logger, "INFO", "[LOGOUT]",
        f"User logged out: {username}",
        username=username
    )
    
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="auth_session")
    
    return response
