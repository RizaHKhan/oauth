# Resource Server API Contract

**Service**: Resource Server  
**Base URL**: `http://localhost:9001`  
**Version**: 1.0.0  
**Purpose**: Protected API that validates OAuth2 tokens and serves resources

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
  "service": "resource-server",
  "version": "1.0.0",
  "timestamp": "2025-10-25T14:30:00Z"
}
```

---

### 2. Get User Profile

**Endpoint**: `GET /api/profile`  
**Description**: Returns authenticated user's profile  
**Authentication**: Bearer token required  
**Required Scope**: `read:profile`

**Request Headers**:
```http
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Example Request**:
```http
GET /api/profile HTTP/1.1
Host: localhost:9001
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Success Response** (200 OK):
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "created_at": "2025-10-25T10:00:00Z",
  "user_id": "1"
}
```

**Error Response - Missing Token** (401 Unauthorized):
```json
{
  "error": "unauthorized",
  "error_description": "Bearer token required"
}
```

**Error Response - Invalid Token** (401 Unauthorized):
```json
{
  "error": "invalid_token",
  "error_description": "Token signature verification failed"
}
```

**Error Response - Expired Token** (401 Unauthorized):
```json
{
  "error": "invalid_token",
  "error_description": "Token has expired"
}
```

**Error Response - Insufficient Scope** (403 Forbidden):
```json
{
  "error": "insufficient_scope",
  "error_description": "Token does not have required scope: read:profile"
}
```

**Educational Logging**:
```json
{
  "event": "resource_access",
  "endpoint": "/api/profile",
  "method": "GET",
  "user_id": "alice",
  "client_id": "demo-client",
  "scopes": ["read:profile"],
  "token_valid": true,
  "timestamp": "2025-10-25T14:36:00Z"
}
```

---

### 3. Update User Profile

**Endpoint**: `PUT /api/profile`  
**Description**: Updates authenticated user's profile  
**Authentication**: Bearer token required  
**Required Scope**: `write:profile`  
**Content-Type**: `application/json`

**Request Headers**:
```http
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

**Request Body**:
```json
{
  "email": "alice.updated@example.com"
}
```

**Example Request**:
```http
PUT /api/profile HTTP/1.1
Host: localhost:9001
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "email": "alice.updated@example.com"
}
```

**Success Response** (200 OK):
```json
{
  "username": "alice",
  "email": "alice.updated@example.com",
  "updated_at": "2025-10-25T14:37:00Z"
}
```

**Error Response - Insufficient Scope** (403 Forbidden):
```json
{
  "error": "insufficient_scope",
  "error_description": "Token does not have required scope: write:profile"
}
```

**Educational Logging**:
```json
{
  "event": "resource_modified",
  "endpoint": "/api/profile",
  "method": "PUT",
  "user_id": "alice",
  "client_id": "demo-client",
  "scopes": ["read:profile", "write:profile"],
  "changes": {"email": "alice.updated@example.com"},
  "timestamp": "2025-10-25T14:37:00Z"
}
```

---

### 4. Get User Email

**Endpoint**: `GET /api/email`  
**Description**: Returns authenticated user's email  
**Authentication**: Bearer token required  
**Required Scope**: `read:email`

**Request Headers**:
```http
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Success Response** (200 OK):
```json
{
  "email": "alice@example.com"
}
```

**Note**: Demonstrates fine-grained scope-based access control

---

### 5. Public API (Demo)

**Endpoint**: `GET /api/public`  
**Description**: Public endpoint requiring no authentication  
**Authentication**: None

**Success Response** (200 OK):
```json
{
  "message": "This is a public endpoint - no authentication required",
  "timestamp": "2025-10-25T14:38:00Z"
}
```

**Educational Purpose**: Demonstrates contrast between public and protected endpoints

---

## Token Validation Process

### JWT Validation Steps

1. **Extract token** from `Authorization: Bearer <token>` header
2. **Decode JWT header** to verify algorithm (must be RS256)
3. **Verify signature** using authorization server's public key
4. **Validate claims**:
   - `exp` (expiration) - token not expired
   - `aud` (audience) - matches this resource server
   - `iss` (issuer) - matches authorization server URL
5. **Check scope** - token contains required scope for endpoint
6. **Extract user identity** from `sub` claim

**Educational Logging at Each Step**:
```json
{
  "event": "token_validation",
  "step": "signature_verification",
  "result": "success",
  "algorithm": "RS256",
  "timestamp": "2025-10-25T14:39:00Z"
}
```

```json
{
  "event": "token_validation",
  "step": "expiration_check",
  "result": "success",
  "expires_at": 1729865400,
  "current_time": 1729864900,
  "time_remaining_seconds": 500,
  "timestamp": "2025-10-25T14:39:00Z"
}
```

```json
{
  "event": "scope_check",
  "required_scope": "read:profile",
  "token_scopes": ["read:profile", "write:profile"],
  "result": "authorized",
  "timestamp": "2025-10-25T14:39:00Z"
}
```

---

## Environment Variables

```bash
# Server Configuration
RESOURCE_SERVER_PORT=5001
RESOURCE_SERVER_HOST=0.0.0.0

# Database
DATABASE_URL=postgresql://oauth_user:oauth_pass@database:5432/oauth_db

# JWT Configuration
JWT_PUBLIC_KEY_PATH=/app/keys/public.pem
JWT_ALGORITHM=RS256
JWT_ISSUER=http://localhost:9000
JWT_AUDIENCE=resource-api

# Authorization Server
AUTH_SERVER_URL=http://auth-server:5000

# Logging
LOG_LEVEL=DEBUG
LOG_FORMAT=json
```

---

## Scope Definitions

| Scope | Description | Endpoints |
|-------|-------------|-----------|
| `read:profile` | Read user profile information | GET /api/profile |
| `write:profile` | Update user profile information | PUT /api/profile |
| `read:email` | Read user email address | GET /api/email |
| `read:api` | Generic API read access (client_credentials) | All GET endpoints |
| `write:api` | Generic API write access (client_credentials) | All PUT/POST/DELETE endpoints |

---

## Error Responses

### Standard OAuth2 Error Format

All error responses follow this structure:

```json
{
  "error": "error_code",
  "error_description": "Human-readable description"
}
```

### Error Codes

| HTTP Status | Error Code | Description |
|-------------|------------|-------------|
| 401 | `unauthorized` | No token provided |
| 401 | `invalid_token` | Token invalid, expired, or malformed |
| 403 | `insufficient_scope` | Token lacks required scope |
| 404 | `not_found` | Resource not found |
| 500 | `server_error` | Internal server error |

---

## Testing Examples

### cURL Examples

**Access protected endpoint with valid token**:
```bash
# First, get a token from authorization server
TOKEN=$(curl -s -X POST http://localhost:9000/oauth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=service-client" \
  -d "client_secret=service-secret" \
  -d "scope=read:api" | jq -r .access_token)

# Use token to access resource server
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:9001/api/profile
```

**Access without token (should fail)**:
```bash
curl http://localhost:9001/api/profile
# Expected: 401 Unauthorized
```

**Access with expired token (should fail)**:
```bash
curl -H "Authorization: Bearer EXPIRED_TOKEN_HERE" \
  http://localhost:9001/api/profile
# Expected: 401 Unauthorized - Token has expired
```

**Access with insufficient scope (should fail)**:
```bash
# Get token with only read:profile scope
TOKEN=$(curl -s -X POST http://localhost:9000/oauth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=service-client" \
  -d "client_secret=service-secret" \
  -d "scope=read:profile" | jq -r .access_token)

# Try to update profile (requires write:profile)
curl -X PUT -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"email": "new@example.com"}' \
  http://localhost:9001/api/profile
# Expected: 403 Forbidden - Insufficient scope
```

**Access public endpoint (no token needed)**:
```bash
curl http://localhost:9001/api/public
# Expected: 200 OK
```

---

## Integration with Authorization Server

### Public Key Retrieval

Resource server needs authorization server's public key to validate JWT signatures.

**Option 1: Shared Volume** (simple, for learning):
```yaml
# docker-compose.yml
volumes:
  jwt-keys:

services:
  auth-server:
    volumes:
      - jwt-keys:/app/keys
  
  resource-server:
    volumes:
      - jwt-keys:/app/keys:ro  # Read-only
```

**Option 2: JWKS Endpoint** (production-like):
```bash
# Resource server fetches public key from auth server
curl http://localhost:9000/.well-known/jwks.json
```

---

## Security Considerations

### Token Validation
- Always validate token signature before trusting claims
- Check expiration on every request
- Verify audience claim matches this resource server
- Never accept tokens with `none` algorithm

### Scope Enforcement
- Each endpoint must explicitly check required scopes
- Fail closed (deny by default if scope check uncertain)
- Log all authorization failures for security monitoring

### Rate Limiting
- Consider rate limiting per client_id (future enhancement)
- Prevent token enumeration attacks

### HTTPS Only (Production)
- Current setup uses HTTP for educational simplicity
- Production must use HTTPS/TLS to protect tokens in transit
