import base64
import hashlib
import secrets
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from src.config import settings
from src.logger import log_with_prefix, setup_logger

logger = setup_logger(__name__, settings.log_level)

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/")
async def home(request: Request):
    user = request.session.get("user")
    access_token = request.session.get("access_token")

    log_with_prefix(
        logger, "INFO", "[HOME_PAGE]", "Home page requested", authenticated=bool(user)
    )

    return templates.TemplateResponse(
        "home.html",
        {"request": request, "user": user, "authenticated": bool(access_token)},
    )


@router.get("/login")
async def login(request: Request):
    log_with_prefix(
        logger, "INFO", "[OAUTH2_FLOW]", "Initiating OAuth2 authorization code flow"
    )

    code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode('utf-8')).digest()
    ).decode('utf-8').rstrip('=')
    
    request.session["pkce_verifier"] = code_verifier
    
    log_with_prefix(
        logger,
        "INFO",
        "[PKCE_GENERATED]",
        "PKCE generated and stored in session",
        verifier_length=len(code_verifier),
        challenge=code_challenge,
    )

    authorize_params = {
        "response_type": "code",
        "client_id": settings.oauth2_client_id,
        "redirect_uri": settings.oauth2_redirect_uri,
        "scope": "profile email",
        "state": "random_state_value",
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }

    authorize_url = (
        f"{settings.authorization_server_url}/authorize?{urlencode(authorize_params)}"
    )

    log_with_prefix(
        logger,
        "INFO",
        "[OAUTH2_REDIRECT]",
        "Redirecting to authorization server",
        url=authorize_url,
    )

    return RedirectResponse(url=authorize_url)


@router.get("/callback")
async def callback(
    request: Request,
    code: str = Query(None),
    state: str = Query(None),
    error: str = Query(None),
    error_description: str = Query(None),
):
    log_with_prefix(
        logger,
        "INFO",
        "[CALLBACK_DEBUG]",
        "Callback received",
        cookies=dict(request.cookies),
        headers_cookie=request.headers.get("cookie"),
    )
    
    if error:
        log_with_prefix(
            logger,
            "WARNING",
            "[OAUTH2_ERROR]",
            f"Authorization error: {error}",
            error=error,
            error_description=error_description,
        )

        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": error,
                "error_description": error_description or "Authorization failed",
            },
        )

    if not code:
        log_with_prefix(
            logger, "WARNING", "[OAUTH2_ERROR]", "No authorization code received"
        )

        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": "Invalid callback",
                "error_description": "No authorization code received",
            },
        )

    log_with_prefix(
        logger,
        "INFO",
        "[OAUTH2_CALLBACK]",
        "Authorization code received, exchanging for token",
        code=code[:10] + "...",
    )

    code_verifier = request.session.get("pkce_verifier")
    
    log_with_prefix(
        logger,
        "INFO",
        "[PKCE_RETRIEVED]",
        "PKCE verifier from session",
        has_verifier=bool(code_verifier),
        verifier_length=len(code_verifier) if code_verifier else 0,
        session_keys=list(request.session.keys()),
    )

    token_data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.oauth2_redirect_uri,
        "client_id": settings.oauth2_client_id,
        "client_secret": settings.oauth2_client_secret,
    }
    
    if code_verifier:
        token_data["code_verifier"] = code_verifier

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.authorization_server_internal_url}/token",
                data=token_data,
                timeout=10.0,
            )

            if response.status_code != 200:
                log_with_prefix(
                    logger,
                    "ERROR",
                    "[TOKEN_EXCHANGE_FAILED]",
                    f"Token exchange failed: {response.status_code}",
                    status_code=response.status_code,
                    response=response.text,
                )

                return templates.TemplateResponse(
                    "error.html",
                    {
                        "request": request,
                        "error": "Token exchange failed",
                        "error_description": "Failed to exchange authorization code for access token",
                    },
                )

            token_response = response.json()
            access_token = token_response.get("access_token")

            log_with_prefix(
                logger,
                "INFO",
                "[TOKEN_RECEIVED]",
                "Access token received successfully",
                token_type=token_response.get("token_type"),
                expires_in=token_response.get("expires_in"),
            )

            request.session["access_token"] = access_token
            request.session["refresh_token"] = token_response.get("refresh_token")
            request.session["token_type"] = token_response.get("token_type")
            request.session["scope"] = token_response.get("scope")

            from jose import jwt

            decoded = jwt.decode(access_token, "", options={"verify_signature": False})
            request.session["user"] = {
                "user_id": decoded.get("sub"),
                "client_id": decoded.get("client_id"),
                "scope": decoded.get("scope"),
            }

            log_with_prefix(
                logger,
                "INFO",
                "[LOGIN_SUCCESS]",
                "User logged in successfully via OAuth2",
                user_id=decoded.get("sub"),
            )

            return RedirectResponse(url="/profile", status_code=303)

        except Exception as e:
            log_with_prefix(
                logger,
                "ERROR",
                "[TOKEN_EXCHANGE_ERROR]",
                f"Error during token exchange: {str(e)}",
                error=str(e),
            )

            return templates.TemplateResponse(
                "error.html",
                {
                    "request": request,
                    "error": "Token exchange error",
                    "error_description": str(e),
                },
            )


@router.get("/profile")
async def profile(request: Request):
    user = request.session.get("user")
    access_token = request.session.get("access_token")

    if not user or not access_token:
        log_with_prefix(
            logger,
            "WARNING",
            "[PROFILE_UNAUTHORIZED]",
            "User not authenticated, redirecting to home",
        )
        return RedirectResponse(url="/", status_code=303)

    log_with_prefix(
        logger,
        "INFO",
        "[PROFILE_PAGE]",
        "Profile page requested",
        user_id=user.get("user_id"),
    )

    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "user": user,
            "access_token": access_token,
            "scope": request.session.get("scope"),
        },
    )


@router.post("/logout")
async def logout(request: Request):
    user = request.session.get("user", {})

    log_with_prefix(
        logger, "INFO", "[LOGOUT]", "User logging out", user_id=user.get("user_id")
    )

    request.session.clear()

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="client_session")
    
    return response
