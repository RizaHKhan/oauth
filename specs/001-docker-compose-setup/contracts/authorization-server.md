# Authorization Server API Contract

**Service**: Authorization Server  
**Base URL**: `http://localhost:9000`  
**Version**: 1.0.0  
**Purpose**: Issues OAuth2 access tokens and manages authorization flows

---

## Endpoints

### 1. Health Check

**Endpoint**: `GET /health`  
**Description**: Returns service health status  
**Authentication**: None

**Response** (200 OK):
```json
{
  "status": "healthy",
  "service": "authorization-server",
  "version": "1.0.0",
  "timestamp": "2025-10-25T14:30:00Z"
}
```

---

### 2. Authorization Endpoint

**Endpoint**: `GET /oauth/authorize`  
**Description**: Initiates OAuth2 authorization code flow  
**Authentication**: User session required (cookie-based - if no valid session cookie, redirects to login page)

**Query Parameters**:
```
client_id          (required) - Client identifier
redirect_uri       (required) - Callback URL after authorization
response_type      (required) - Must be "code"
scope              (optional) - Space-separated list of scopes
state              (required) - CSRF protection token
code_challenge     (optional) - PKCE code challenge (SHA256 of verifier)
code_challenge_method (optional) - Must be "S256" if code_challenge present
```

**Example Request**:
```http
GET /oauth/authorize?client_id=demo-client&redirect_uri=http://localhost:9002/callback&response_type=code&scope=read:profile&state=abc123&code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM&code_challenge_method=S256 HTTP/1.1
Host: localhost:9000
Cookie: session=...
```

**Success Response** (302 Redirect):
```http
HTTP/1.1 302 Found
Location: http://localhost:9002/callback?code=AUTH_CODE_HERE&state=abc123
```

**Error Response** (302 Redirect):
```http
HTTP/1.1 302 Found
Location: http://localhost:9002/callback?error=invalid_request&error_description=Missing+client_id&state=abc123
```

**OAuth2 Error Codes**:
- `invalid_request` - Missing required parameter
- `unauthorized_client` - Client not authorized for this grant type
- `access_denied` - User denied authorization
- `unsupported_response_type` - response_type not supported
- `invalid_scope` - Requested scope invalid or unknown
- `server_error` - Internal server error

**Educational Logging**:
```json
{
  "event": "authorization_request",
  "client_id": "demo-client",
  "redirect_uri": "http://localhost:9002/callback",
  "scope": "read:profile",
  "pkce_enabled": true,
  "code_challenge_method": "S256",
  "timestamp": "2025-10-25T14:30:00Z"
}
```

---

### 3. Token Endpoint

**Endpoint**: `POST /oauth/token`  
**Description**: Exchanges authorization code for access token or refreshes access token  
**Authentication**: Client credentials (client_id + client_secret)  
**Content-Type**: `application/x-www-form-urlencoded`

#### 3a. Authorization Code Grant

**Request Body**:
```
grant_type=authorization_code
code=AUTH_CODE_HERE
redirect_uri=http://localhost:9002/callback
client_id=demo-client
client_secret=demo-secret
code_verifier=ORIGINAL_VERIFIER_STRING (required if PKCE used)
```

**Example Request**:
```http
POST /oauth/token HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&code=abc123def456&redirect_uri=http://localhost:9002/callback&client_id=demo-client&client_secret=demo-secret&code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk
```

**Success Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "refresh_token": "def50200abc...",
  "scope": "read:profile"
}
```

**Error Response** (400 Bad Request):
```json
{
  "error": "invalid_grant",
  "error_description": "Authorization code is invalid or expired"
}
```

**Educational Logging**:
```json
{
  "event": "token_issued",
  "grant_type": "authorization_code",
  "client_id": "demo-client",
  "user_id": "alice",
  "scope": "read:profile",
  "access_token_expires_in": 900,
  "refresh_token_issued": true,
  "pkce_verified": true,
  "timestamp": "2025-10-25T14:31:00Z"
}
```

#### 3b. Client Credentials Grant

**Request Body**:
```
grant_type=client_credentials
client_id=service-client
client_secret=service-secret
scope=read:api (optional)
```

**Example Request**:
```http
POST /oauth/token HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&client_id=service-client&client_secret=service-secret&scope=read:api
```

**Success Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "scope": "read:api"
}
```

**Note**: No refresh token issued for client_credentials grant (token represents client, not user)

**Educational Logging**:
```json
{
  "event": "token_issued",
  "grant_type": "client_credentials",
  "client_id": "service-client",
  "scope": "read:api",
  "access_token_expires_in": 900,
  "refresh_token_issued": false,
  "timestamp": "2025-10-25T14:32:00Z"
}
```

#### 3c. Refresh Token Grant

**Request Body**:
```
grant_type=refresh_token
refresh_token=def50200abc...
client_id=demo-client
client_secret=demo-secret
scope=read:profile (optional, must be subset of original)
```

**Example Request**:
```http
POST /oauth/token HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token&refresh_token=def50200abc...&client_id=demo-client&client_secret=demo-secret
```

**Success Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "refresh_token": "def50200xyz...",
  "scope": "read:profile"
}
```

**Note**: New refresh token issued (refresh token rotation for security)

**Educational Logging**:
```json
{
  "event": "token_refreshed",
  "client_id": "demo-client",
  "user_id": "alice",
  "old_refresh_token": "def502...abc",
  "new_refresh_token": "def502...xyz",
  "access_token_expires_in": 900,
  "timestamp": "2025-10-25T14:33:00Z"
}
```

**Token Endpoint Error Codes**:
- `invalid_request` - Missing required parameter
- `invalid_client` - Client authentication failed
- `invalid_grant` - Authorization code/refresh token invalid or expired
- `unauthorized_client` - Client not authorized for this grant type
- `unsupported_grant_type` - Grant type not supported
- `invalid_scope` - Requested scope exceeds original grant

---

### 4. Token Introspection Endpoint

**Endpoint**: `POST /oauth/introspect`  
**Description**: Validates token and returns metadata  
**Authentication**: Client credentials required  
**Content-Type**: `application/x-www-form-urlencoded`

**Request Body**:
```
token=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
client_id=resource-server
client_secret=resource-secret
```

**Example Request**:
```http
POST /oauth/introspect HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

token=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...&client_id=resource-server&client_secret=resource-secret
```

**Success Response - Active Token** (200 OK):
```json
{
  "active": true,
  "scope": "read:profile write:profile",
  "client_id": "demo-client",
  "username": "alice",
  "token_type": "Bearer",
  "exp": 1729865400,
  "iat": 1729864500,
  "sub": "alice",
  "aud": "resource-api"
}
```

**Success Response - Inactive Token** (200 OK):
```json
{
  "active": false
}
```

**Educational Logging**:
```json
{
  "event": "token_introspection",
  "requesting_client": "resource-server",
  "token_active": true,
  "token_subject": "alice",
  "token_client": "demo-client",
  "timestamp": "2025-10-25T14:34:00Z"
}
```

---

### 5. Token Revocation Endpoint

**Endpoint**: `POST /oauth/revoke`  
**Description**: Revokes access or refresh token  
**Authentication**: Client credentials required  
**Content-Type**: `application/x-www-form-urlencoded`

**Request Body**:
```
token=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
client_id=demo-client
client_secret=demo-secret
token_type_hint=access_token (optional: access_token or refresh_token)
```

**Example Request**:
```http
POST /oauth/revoke HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

token=def50200abc...&client_id=demo-client&client_secret=demo-secret&token_type_hint=refresh_token
```

**Success Response** (200 OK):
```json
{
  "revoked": true
}
```

**Note**: Revoking a refresh token also revokes associated access tokens

**Educational Logging**:
```json
{
  "event": "token_revoked",
  "client_id": "demo-client",
  "token_type": "refresh_token",
  "revoked_count": 2,
  "timestamp": "2025-10-25T14:35:00Z"
}
```

---

### 6. Login Endpoint (Educational Purposes)

**Endpoint**: `POST /login`  
**Description**: Authenticates user and creates browser session  
**Authentication**: None  
**Content-Type**: `application/x-www-form-urlencoded`

**Session Behavior**: Authorization server sets HttpOnly session cookies upon successful login. User remains authenticated for the browser session, eliminating repeated login prompts during authorization code flows. Session cookies are NOT used for API authentication - only OAuth2 access tokens authenticate API requests.

**Request Body**:
```
username=alice
password=password123
```

**Example Request**:
```http
POST /login HTTP/1.1
Host: localhost:9000
Content-Type: application/x-www-form-urlencoded

username=alice&password=password123
```

**Success Response** (200 OK):
```json
{
  "success": true,
  "username": "alice",
  "session_id": "sess_abc123"
}
```

Sets session cookie (stored in browser, enables seamless re-authorization):
```http
Set-Cookie: session=sess_abc123; Path=/; HttpOnly; SameSite=Lax; Max-Age=3600
```

**Error Response** (401 Unauthorized):
```json
{
  "error": "invalid_credentials",
  "error_description": "Invalid username or password"
}
```

**Educational Logging**:
```json
{
  "event": "user_login",
  "username": "alice",
  "session_id": "sess_abc123",
  "session_expires_at": "2025-10-25T15:30:00Z",
  "timestamp": "2025-10-25T14:30:00Z"
}
```

---

### 7. Consent Endpoint (Educational Purposes)

**Endpoint**: `POST /oauth/consent`  
**Description**: User grants/denies authorization  
**Authentication**: User session required  
**Content-Type**: `application/x-www-form-urlencoded`

**Request Body**:
```
client_id=demo-client
scope=read:profile write:profile
action=allow (or "deny")
state=abc123
redirect_uri=http://localhost:9002/callback
```

**Success Response - Allowed** (302 Redirect):
```http
HTTP/1.1 302 Found
Location: http://localhost:9002/callback?code=AUTH_CODE&state=abc123
```

**Success Response - Denied** (302 Redirect):
```http
HTTP/1.1 302 Found
Location: http://localhost:9002/callback?error=access_denied&state=abc123
```

---

## JWT Token Structure

### Access Token Claims

```json
{
  "iss": "http://localhost:9000",
  "sub": "alice",
  "aud": "resource-api",
  "exp": 1729865400,
  "iat": 1729864500,
  "client_id": "demo-client",
  "scope": "read:profile write:profile"
}
```

**Claim Definitions**:
- `iss` (issuer) - Authorization server URL
- `sub` (subject) - User identifier (or client_id for client_credentials)
- `aud` (audience) - Resource server identifier
- `exp` (expiration) - Unix timestamp when token expires
- `iat` (issued at) - Unix timestamp when token was issued
- `client_id` - OAuth2 client identifier
- `scope` - Space-separated list of granted scopes

**Signature**: RS256 (RSA with SHA-256)

---

## Environment Variables

```bash
# Server Configuration
AUTH_SERVER_PORT=5000
AUTH_SERVER_HOST=0.0.0.0
SECRET_KEY=<random-secret-for-sessions>

# Database
DATABASE_URL=postgresql://oauth_user:oauth_pass@database:5432/oauth_db

# JWT Configuration
JWT_PRIVATE_KEY_PATH=/app/keys/private.pem
JWT_PUBLIC_KEY_PATH=/app/keys/public.pem
JWT_ALGORITHM=RS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30

# OAuth2 Configuration
ENABLE_PKCE=true
AUTHORIZATION_CODE_EXPIRE_SECONDS=600

# Logging
LOG_LEVEL=DEBUG
LOG_FORMAT=json
```

---

## Security Considerations

### PKCE (Proof Key for Code Exchange)
- **Required for public clients** (mobile apps, SPAs)
- **Recommended for confidential clients** (additional security layer)
- Prevents authorization code interception attacks

### Token Expiration
- **Access tokens**: Short-lived (15 minutes) to limit exposure
- **Refresh tokens**: Long-lived (30 days) but rotated on each use
- **Authorization codes**: Very short-lived (10 minutes)

### Client Authentication
- Client secret must be kept confidential
- Never expose client credentials in frontend code
- Use environment variables, never hardcode

### State Parameter
- Required for CSRF protection
- Client generates random value
- Server echoes back in redirect
- Client validates match

---

## Example OAuth2 Flows

### Authorization Code Flow with PKCE

```
1. Client generates code_verifier (random string)
2. Client computes code_challenge = base64url(SHA256(code_verifier))

3. Client → User-Agent → Authorization Server
   GET /oauth/authorize?
     client_id=demo-client&
     redirect_uri=http://localhost:9002/callback&
     response_type=code&
     scope=read:profile&
     state=xyz789&
     code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM&
     code_challenge_method=S256

4. User authenticates (POST /login)

5. User grants consent (POST /oauth/consent with action=allow)

6. Authorization Server → User-Agent → Client
   302 Redirect: http://localhost:9002/callback?code=ABC123&state=xyz789

7. Client → Authorization Server
   POST /oauth/token
   grant_type=authorization_code&
   code=ABC123&
   redirect_uri=http://localhost:9002/callback&
   client_id=demo-client&
   client_secret=demo-secret&
   code_verifier=ORIGINAL_VERIFIER

8. Authorization Server validates:
   - Code is valid and not expired
   - redirect_uri matches original request
   - SHA256(code_verifier) matches stored code_challenge
   - Client credentials are valid

9. Authorization Server → Client
   {
     "access_token": "eyJhbG...",
     "token_type": "Bearer",
     "expires_in": 900,
     "refresh_token": "def502...",
     "scope": "read:profile"
   }

10. Client uses access_token to call Resource Server APIs
```

---

## Testing Examples

### cURL Examples

**Authorization Code Flow** (manual):
```bash
# Step 1: Get authorization code (open in browser)
open "http://localhost:9000/oauth/authorize?client_id=demo-client&redirect_uri=http://localhost:9002/callback&response_type=code&scope=read:profile&state=test123&code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM&code_challenge_method=S256"

# Step 2: After redirect, extract code from URL and exchange
curl -X POST http://localhost:9000/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code" \
  -d "code=YOUR_CODE_HERE" \
  -d "redirect_uri=http://localhost:9002/callback" \
  -d "client_id=demo-client" \
  -d "client_secret=demo-secret" \
  -d "code_verifier=dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"
```

**Client Credentials Flow**:
```bash
curl -X POST http://localhost:9000/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=service-client" \
  -d "client_secret=service-secret" \
  -d "scope=read:api"
```

**Token Introspection**:
```bash
curl -X POST http://localhost:9000/oauth/introspect \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=YOUR_ACCESS_TOKEN" \
  -d "client_id=resource-server" \
  -d "client_secret=resource-secret"
```

**Token Revocation**:
```bash
curl -X POST http://localhost:9000/oauth/revoke \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=YOUR_REFRESH_TOKEN" \
  -d "client_id=demo-client" \
  -d "client_secret=demo-secret" \
  -d "token_type_hint=refresh_token"
```
