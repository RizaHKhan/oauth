# OAuth2 PKCE Fix Summary

## Issue
Authorization code flow with PKCE was failing with `invalid_grant` error. The authorization server logged "PKCE verification failed" for all token exchange requests.

## Root Cause
**Session cookie name collision on localhost domain:**

Both the client app and authorization server used the default session cookie name `"session"`. During the OAuth flow:

1. Client app stored PKCE verifier in session at `/login`
2. User redirected to authorization server (localhost:8000)  
3. Authorization server created its own session with same cookie name `"session"`
4. Browser overwrote client app's session cookie with auth server's session cookie
5. At `/callback`, client app couldn't retrieve PKCE verifier (session appeared empty)
6. Token exchange failed without `code_verifier` parameter

## Solution
Configured unique session cookie names for each service:

**Client App** (`client-app/src/main.py:20`):
```python
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret_key,
    same_site='lax',
    https_only=False,
    session_cookie='client_session'  # ← Changed from default 'session'
)
```

**Authorization Server** (`authorization-server/src/main.py:16`):
```python
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret_key,
    same_site='lax',
    https_only=False,
    session_cookie='auth_session'  # ← Changed from default 'session'
)
```

## Verification

### Automated Tests (`test_pkce_fix.sh`)
✅ **Test 1**: Valid PKCE flow with code_verifier - SUCCESS  
✅ **Test 2**: Missing code_verifier properly rejected - SUCCESS  
✅ **Test 3**: Wrong code_verifier properly rejected - SUCCESS

### Manual Browser Test
1. Clear browser cookies for `localhost:8002` and `localhost:8000`
2. Navigate to http://localhost:8002
3. Click "Login with OAuth2"
4. Login with `alice` / `password123`
5. Grant consent
6. ✅ Successfully redirected to profile page with user info

## Files Modified
- `/home/khanr/oauth/client-app/src/main.py` (line 20)
- `/home/khanr/oauth/authorization-server/src/main.py` (line 16)

## Result
OAuth2 authorization code flow with PKCE now works correctly. PKCE verifier persists through the entire OAuth flow, and token exchange succeeds with proper security validation.

## Note for Production
In production environments where services run on different domains (e.g., `app.example.com` and `auth.example.com`), this cookie collision wouldn't occur because cookies are scoped to their domain. However, using unique cookie names is still a best practice for:
- Preventing issues in development/testing environments
- Supporting scenarios where multiple OAuth applications share the same domain
- Avoiding confusion when debugging session-related issues
