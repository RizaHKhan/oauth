# Technical Research: Docker Compose OAuth2 Infrastructure

**Feature**: 001-docker-compose-setup  
**Research Date**: 2025-10-25  
**Purpose**: Evaluate technical options for implementing a Docker-based OAuth2 learning environment

## Research Questions

1. Which language/framework best serves educational OAuth2 implementation?
2. What database system provides the right balance of learning value and OAuth2 requirements?
3. How should tokens be implemented (JWT vs opaque) for maximum observability?
4. What port allocation and networking strategy supports easy local development?
5. How to implement comprehensive logging without exposing secrets?

---

## 1. Language & Framework Selection

### Option A: Python + FastAPI + Authlib ⭐ RECOMMENDED

**Pros**:
- **FastAPI**: Modern, fast, automatic OpenAPI docs (educational value)
- **Authlib**: Production-grade OAuth2 library with excellent documentation
- Python's readability aligns with "Educational Clarity" principle
- Async support for better performance than Flask
- Automatic request validation via Pydantic
- Interactive API docs at `/docs` endpoint (Swagger UI)
- JSON Web Token libraries well-supported (PyJWT)
- SQLAlchemy ORM makes database schema educational and visible

**Cons**:
- Slightly more concepts than Flask (async/await)
- Less familiar than Express for JavaScript developers

**Code Clarity Example**:
```python
@app.get('/oauth/authorize')
async def authorize(
    client_id: str,
    redirect_uri: str,
    response_type: str,
    scope: str = None
):
    # Educational logging
    logger.info(f"Authorization request: client_id={client_id}, scope={scope}")
    # Clear OAuth2 flow with type safety
    return await authorization.create_authorization_response(grant_user=current_user)
```

**Authlib Features**:
- Built-in OAuth2 server implementation
- Support for all grant types (authorization code, client credentials, refresh token)
- PKCE support out of the box
- Token introspection and revocation endpoints
- Extensible for custom claims and scopes

**Why FastAPI over Flask**:
- Automatic API documentation (learners can explore endpoints)
- Built-in request validation (catches errors early)
- Modern async patterns (better for I/O-bound OAuth2 operations)
- Type hints improve code clarity

### Option B: Node.js + Express + node-oauth2-server

**Pros**:
- JavaScript ubiquity makes it accessible to web developers
- Express is minimal and widely understood
- Async/await patterns natural for OAuth2 flows
- npm ecosystem large
- Good for learners already familiar with JavaScript

**Cons**:
- node-oauth2-server less feature-complete than Authlib
- No automatic API documentation (need to add Swagger manually)
- Weaker type safety without TypeScript
- Less robust OAuth2 library ecosystem

**Code Example**:
```javascript
app.get('/oauth/authorize', async (req, res) => {
  const { client_id, redirect_uri, response_type, scope } = req.query;
  
  // Educational logging
  logger.info(`Authorization request: client_id=${client_id}, scope=${scope}`);
  
  // OAuth2 flow handling
  const authCode = await oauth2Server.authorize(req, res);
  return res.json(authCode);
});
```

### Option C: Python + Flask + Authlib

**Pros**:
- Simpler than FastAPI (synchronous by default)
- Flask widely known in Python community
- Same Authlib benefits as FastAPI option

**Cons**:
- No automatic API documentation
- Less modern than FastAPI
- Synchronous only (unless using async extensions)

**Decision**: **Python + FastAPI + Authlib** provides optimal balance of:
- Modern, educational-friendly features (auto docs, validation)
- Production-grade OAuth2 library (Authlib)
- Readability and clarity (Python + type hints)
- Ease of learning (clear async patterns, automatic error handling)

**Alternative**: Node.js + Express is acceptable if team prefers JavaScript, but requires manual API documentation setup.

---

## 2. Database Selection

### Option A: PostgreSQL 15+ ⭐ RECOMMENDED

**Pros**:
- Industry standard for OAuth2 implementations
- ACID compliance demonstrates proper token/consent management
- JSON column support for storing token claims and metadata
- Excellent Docker image with initialization script support
- Clear schema visualization aids learning
- Production-relevant experience

**Cons**:
- More complex than SQLite
- Requires understanding of relational concepts (but this is educational value)

**Schema Benefits**:
```sql
-- Clear demonstration of OAuth2 entities
CREATE TABLE oauth2_clients (
    client_id VARCHAR(48) PRIMARY KEY,
    client_secret VARCHAR(120),
    grant_types TEXT[],  -- Array type demonstrates allowed flows
    redirect_uris TEXT[],
    scope TEXT
);

-- Token lifecycle visible in database
CREATE TABLE oauth2_tokens (
    access_token VARCHAR(255) PRIMARY KEY,
    client_id VARCHAR(48) REFERENCES oauth2_clients(client_id),
    user_id INTEGER REFERENCES users(id),
    scope TEXT,
    expires_at TIMESTAMP,
    revoked BOOLEAN DEFAULT FALSE
);
```

### Option B: SQLite

**Pros**: 
- Zero configuration
- File-based simplicity

**Cons**:
- Less production-relevant
- Weaker concurrency (not educational for multi-user scenarios)
- No network access (can't demonstrate remote database patterns)

**Decision**: **PostgreSQL 15** aligns with constitution's "production-like patterns" while maintaining educational clarity through visible schema.

---

## 3. Token Implementation Strategy

### JWT Tokens (JSON Web Tokens) ⭐ RECOMMENDED for Learning

**Why JWT for Educational Context**:

1. **Self-Describing**: Learners can decode tokens at jwt.io to see claims
2. **Observable**: Token structure visible in logs (header.payload.signature)
3. **No Introspection Required**: Resource server validates locally (demonstrates signature verification)
4. **Teaches Cryptography**: Exposes concepts of signing, public/private keys

**Educational Logging Example**:
```
[AUTH-SERVER] Token issued:
  Client: demo-client
  User: alice@example.com
  Scopes: read:profile write:profile
  Expires: 2025-10-25T15:30:00Z
  Claims: {"sub": "alice", "aud": "resource-api", "iat": 1729865400}
```

**Structure**:
- **Header**: Algorithm (RS256 for asymmetric signing)
- **Payload**: Standard claims (sub, aud, exp, scope) + custom claims
- **Signature**: RS256 signature for verification

**Security Considerations**:
- Private key kept only in auth server
- Public key shared with resource server for validation
- Short expiration times (15 minutes) with refresh token rotation
- Token cannot be revoked without additional introspection (trade-off documented)

### Alternative: Opaque Tokens + Introspection

**Why Not Recommended for Learning**:
- Requires introspection endpoint call (additional network hop obscures flow)
- Token contents not visible to learner
- More complex to debug

**Decision**: **JWT with RS256 signing** provides maximum educational transparency while teaching real-world token security.

---

## 4. Service Architecture & Port Allocation

### Docker Compose Network Strategy

**Network Design**:
```yaml
networks:
  oauth-network:
    driver: bridge
    name: oauth2-learning-net
```

**Single network** for all services - simpler than multiple networks, sufficient for learning isolation.

### Port Allocation

| Service | Container Port | Host Port | Protocol | Purpose |
|---------|---------------|-----------|----------|---------|
| Authorization Server | 5000 | 9000 | HTTP | OAuth2 endpoints (/authorize, /token) |
| Resource Server | 5001 | 9001 | HTTP | Protected API endpoints |
| Client Application | 5002 | 9002 | HTTP | Web UI for initiating flows |
| PostgreSQL | 5432 | 5432 | TCP | Database access (also accessible from host for inspection) |

**Port Rationale**:
- 9000-series ports avoid common conflicts (8000, 3000, 5000 often in use)
- Sequential numbering easy to remember
- PostgreSQL on standard 5432 for familiarity
- All HTTP initially (HTTPS in future learning module)

### Service Dependencies

```yaml
services:
  database:
    # Starts first, no dependencies
    
  auth-server:
    depends_on:
      database:
        condition: service_healthy
        
  resource-server:
    depends_on:
      auth-server:
        condition: service_healthy  # Needs public key from auth server
        
  client-app:
    depends_on:
      auth-server:
        condition: service_healthy
```

**Health Check Strategy**:
- Database: `pg_isready` command
- Auth Server: HTTP GET to `/health` endpoint
- Resource Server: HTTP GET to `/health` endpoint  
- Client App: HTTP GET to `/health` endpoint

---

## 5. Logging & Observability Strategy

### Logging Format

**Structured JSON Logging** for all services:

```json
{
  "timestamp": "2025-10-25T14:23:45.123Z",
  "service": "auth-server",
  "level": "INFO",
  "event": "token_issued",
  "client_id": "demo-client",
  "user_id": "alice",
  "scopes": ["read:profile", "write:profile"],
  "token_type": "Bearer",
  "expires_in": 900,
  "grant_type": "authorization_code"
}
```

**Benefits**:
- Parseable by log aggregation tools
- Easy to grep for specific events
- Timestamps for flow tracing
- Service labels for filtering (`docker-compose logs auth-server`)

### Key Events to Log

**Authorization Server**:
- Authorization requests (`authorization_request`)
- User consent display (`consent_prompt`)
- Authorization code generation (`code_issued`)
- Token requests (`token_request`)
- Token issuance (`token_issued`)
- Token refresh (`token_refreshed`)
- Errors with OAuth2 error codes (`oauth_error`)

**Resource Server**:
- Token validation attempts (`token_validation`)
- Protected resource access (`resource_access`)
- Scope enforcement (`scope_check`)
- Invalid token rejections (`invalid_token`)

**Client Application**:
- Flow initiation (`flow_started`)
- Authorization redirect (`redirect_to_auth`)
- Code exchange (`code_exchange`)
- API calls with token (`api_request`)
- Token refresh attempts (`refresh_attempt`)

### Secret Redaction

**What to Redact**:
- `client_secret` - always redacted
- `authorization_code` - show first 8 chars only (`abcd1234...`)
- `access_token` - show first/last 6 chars (`eyJhbG...2fj3k`)
- `refresh_token` - show first/last 6 chars
- User passwords - never log

**What to Show** (Educational Value):
- JWT token structure (header, payload, signature as separate fields)
- Token claims (decoded payload)
- Client IDs (not secrets)
- Scopes requested/granted
- Redirect URIs
- Grant types
- Token expiration times

**Example Redacted Log**:
```json
{
  "event": "token_issued",
  "access_token": "eyJhbG...j3k2fQ",
  "token_claims": {
    "sub": "alice",
    "scope": "read:profile",
    "exp": 1729865400
  },
  "client_id": "demo-client",
  "client_secret": "[REDACTED]"
}
```

### Log Aggregation

**Development**: `docker-compose logs -f` sufficient for tailing all services

**Future Enhancement**: ELK stack (Elasticsearch + Logstash + Kibana) or Loki for advanced log querying and visualization

---

## 6. Security Implementation Details

### Session Cookie Strategy

**Authorization Server Session Management**:
- **Purpose**: Enables seamless user experience during authorization code flows (user logs in once per browser session)
- **Scope**: Session cookies used ONLY for authorization server login state - NOT for API authentication
- **Implementation**: HttpOnly session cookies set after successful `/login` POST
- **Expiration**: 1 hour (configurable via `SESSION_COOKIE_MAX_AGE` env var)
- **Security Attributes**:
  - `HttpOnly=true` - prevents JavaScript access
  - `SameSite=Lax` - CSRF protection
  - `Secure=false` initially (HTTP), `Secure=true` when HTTPS enabled
  - `Max-Age=3600` - explicit 1-hour expiration

**Educational Value**:
- Demonstrates separation of concerns: session auth vs token auth
- Shows browser cookie mechanics for authorization flow UX
- Teaches difference between server sessions (stateful) and JWT tokens (stateless)
- Logs session creation/validation events for observability

**Example Flow with Session Cookies**:
```
1. User opens browser, visits /oauth/authorize (no session cookie)
2. Authorization server redirects to /login page
3. User submits credentials via POST /login
4. Server validates credentials, sets session cookie (Set-Cookie header)
5. Browser stores cookie, redirects to /oauth/authorize
6. Browser sends session cookie automatically
7. Authorization server validates session, shows consent page
8. User approves, receives authorization code
9. Kulala exchanges code for OAuth2 access token
10. API requests use Bearer token (NOT session cookie)
```

### HTTPS/TLS Strategy

**Phase 1 (Current Spec)**: HTTP only for simplicity
- Constitution assumption: "Initial implementation uses HTTP for simplicity"
- TLS adds complexity that obscures OAuth2 learning initially
- Session cookies set with `Secure=false` (will be `Secure=true` in HTTPS phase)

**Phase 2 (Future)**: Self-signed certificates
- Demonstrates TLS requirement in OAuth2 spec
- Teaches certificate validation challenges
- Uses OpenSSL to generate certs in Docker entrypoint
- Update session cookies to `Secure=true`

### PKCE Implementation

**Why PKCE** (Proof Key for Code Exchange):
- Security best practice even for confidential clients
- Prevents authorization code interception
- Educational value: teaches modern OAuth2 security

**Flow Enhancement**:
1. Client generates `code_verifier` (random string)
2. Client computes `code_challenge = SHA256(code_verifier)`
3. Authorization request includes `code_challenge` and `code_challenge_method=S256`
4. Token request includes original `code_verifier`
5. Server validates `SHA256(code_verifier) == code_challenge`

**Logging PKCE**:
```json
{
  "event": "authorization_request",
  "code_challenge": "a3c5f...",
  "code_challenge_method": "S256",
  "pkce_enabled": true
}
```

### Environment Variable Configuration

**Authorization Server** (`.env`):
```bash
# Database
DATABASE_URL=postgresql://oauth_user:oauth_pass@database:5432/oauth_db

# Server
AUTH_SERVER_PORT=5000
AUTH_SERVER_HOST=0.0.0.0
SECRET_KEY=<generated-secret-key>

# JWT Configuration
JWT_PRIVATE_KEY_PATH=/app/keys/private.pem
JWT_PUBLIC_KEY_PATH=/app/keys/public.pem
JWT_ALGORITHM=RS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30

# Session Configuration
SESSION_COOKIE_MAX_AGE=3600  # 1 hour browser session
SESSION_COOKIE_SAMESITE=Lax
SESSION_COOKIE_HTTPONLY=true

# Logging
LOG_LEVEL=DEBUG
LOG_FORMAT=json

# OAuth2 Configuration
ENABLE_PKCE=true
AUTHORIZATION_CODE_EXPIRE_SECONDS=600
```

**Security Notes**:
- Private keys generated at container build time (not committed to Git)
- `.env` file in `.gitignore`
- `.env.example` provided with placeholder values
- Secrets validated at startup (fail fast if missing)
- Session cookies set with HttpOnly and SameSite for security (used only for authorization server login state, NOT for API authentication)

---

## 7. Development Workflow Recommendations

### Container Build Strategy

**Multi-stage Dockerfiles** for each service:

```dockerfile
# Authorization Server Dockerfile
FROM python:3.11-slim as builder

# Install dependencies in builder stage
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

FROM python:3.11-slim

# Copy only necessary files
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .

# Generate JWT keys if not present
RUN mkdir -p /app/keys && \
    openssl genrsa -out /app/keys/private.pem 2048 && \
    openssl rsa -in /app/keys/private.pem -pubout -out /app/keys/public.pem

ENV PATH=/root/.local/bin:$PATH
EXPOSE 5000

CMD ["python", "app.py"]
```

**Benefits**:
- Smaller final images (no build tools)
- Faster rebuilds (cached layers)
- Clear separation of build vs runtime

### Database Initialization

**PostgreSQL init script** (`init.sql`):
```sql
-- Create database and user
CREATE DATABASE oauth_db;
CREATE USER oauth_user WITH PASSWORD 'oauth_pass';
GRANT ALL PRIVILEGES ON DATABASE oauth_db TO oauth_user;

-- Connect to oauth_db and create schema
\c oauth_db;

-- Schema creation handled by SQLAlchemy migrations
-- This script just ensures DB and user exist
```

**SQLAlchemy Models** create tables automatically:
```python
# On first startup
from models import db, Client, User, Token
db.create_all()  # Creates tables based on model definitions
```

### Hot Reload for Development

**Flask Development Server**:
```yaml
# docker-compose.override.yml (for local development)
services:
  auth-server:
    volumes:
      - ./auth-server:/app  # Mount source code
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
    command: flask run --host=0.0.0.0 --reload
```

**Benefits**:
- Code changes reflect without rebuild
- Faster iteration during learning/experimentation
- Development vs production separation

---

## 8. Testing Strategy for Learning

### Integration Tests

**Test OAuth2 Flows End-to-End**:

```python
# tests/integration/test_authorization_code_flow.py
def test_full_authorization_code_flow():
    """Demonstrates complete OAuth2 authorization code flow"""
    
    # Step 1: Client redirects user to authorization endpoint
    auth_response = client.get('/oauth/authorize', params={
        'client_id': 'demo-client',
        'redirect_uri': 'http://localhost:9002/callback',
        'response_type': 'code',
        'scope': 'read:profile',
        'state': 'random-state-123',
        'code_challenge': 'a3c5...',
        'code_challenge_method': 'S256'
    })
    
    # Step 2: User authenticates and consents (simulated)
    # ...
    
    # Step 3: Authorization server redirects with code
    assert 'code=' in auth_response.headers['Location']
    
    # Step 4: Client exchanges code for token
    code = extract_code(auth_response.headers['Location'])
    token_response = client.post('/oauth/token', data={
        'grant_type': 'authorization_code',
        'code': code,
        'client_id': 'demo-client',
        'client_secret': 'demo-secret',
        'redirect_uri': 'http://localhost:9002/callback',
        'code_verifier': 'original-verifier'
    })
    
    # Step 5: Verify token response
    assert token_response.status_code == 200
    assert 'access_token' in token_response.json()
    assert 'refresh_token' in token_response.json()
    
    # Step 6: Use token to access protected resource
    access_token = token_response.json()['access_token']
    api_response = requests.get(
        'http://resource-server:5001/api/profile',
        headers={'Authorization': f'Bearer {access_token}'}
    )
    assert api_response.status_code == 200
```

### Manual Testing with Scripts

**Example Script** (`scripts/test_flow.sh`):
```bash
#!/bin/bash
# Demonstrates authorization code flow step by step

echo "Step 1: Request authorization code"
AUTH_URL="http://localhost:9000/oauth/authorize?client_id=demo-client&redirect_uri=http://localhost:9002/callback&response_type=code&scope=read:profile&state=abc123"
echo "Visit: $AUTH_URL"
echo ""
read -p "Enter the code from redirect: " CODE

echo "Step 2: Exchange code for token"
curl -X POST http://localhost:9000/oauth/token \
  -d "grant_type=authorization_code" \
  -d "code=$CODE" \
  -d "client_id=demo-client" \
  -d "client_secret=demo-secret" \
  -d "redirect_uri=http://localhost:9002/callback"
```

### Postman/Thunder Client Collection

**Pre-configured requests** for all OAuth2 endpoints:
- Authorization request
- Token request (authorization code grant)
- Token request (client credentials grant)
- Token refresh
- Protected resource access
- Token introspection
- Token revocation

---

## 9. Documentation Structure

### README.md (Repository Root)

**Content**:
1. **Overview**: What this project teaches
2. **Quick Start**: `docker-compose up` instructions
3. **Architecture Diagram**: Visual of 4 services
4. **Service Ports**: Table of all exposed ports
5. **Common Commands**: Start, stop, logs, shell access
6. **Learning Path**: Suggested order of exploration
7. **Troubleshooting**: Common issues and solutions

### Service-Level READMEs

**auth-server/README.md**:
- OAuth2 role explanation
- Endpoints documentation (/authorize, /token, /introspect, /revoke)
- Environment variables
- Example curl commands
- JWT key management
- Database schema (users, clients, tokens)

**resource-server/README.md**:
- OAuth2 role explanation
- Protected endpoints
- Token validation process
- Scope enforcement examples
- Example curl commands with valid tokens

**client-app/README.md**:
- OAuth2 role explanation
- Web UI navigation
- Supported grant types
- How to view flow logs
- Configuration options

### Learning Guides

**docs/flows/authorization-code.md**:
- Step-by-step flow diagram
- Log output examples at each step
- What to observe in docker-compose logs
- Security considerations
- PKCE explanation

**docs/flows/client-credentials.md**:
- Machine-to-machine flow explanation
- When to use this grant type
- Log examples
- Scope-based access control

---

## 10. Recommendations Summary

### Technical Stack

| Component | Choice | Rationale |
|-----------|--------|-----------|
| **Language** | Python 3.11 | Readability, educational clarity |
| **Framework** | Flask + Authlib | Minimal, production-grade OAuth2 |
| **Database** | PostgreSQL 15 | Production-relevant, clear schema |
| **Token Format** | JWT (RS256) | Observable, self-describing, educational |
| **Logging** | Structured JSON | Parseable, filterable, professional |
| **Networking** | Single Docker bridge | Simple, sufficient for learning |
| **Port Range** | 9000-9002 | Avoid conflicts, sequential |

### Implementation Priorities

**Phase 0 (Current - Infrastructure)**:
1. Docker Compose setup with 4 services
2. PostgreSQL with persistent volumes
3. Basic health checks and logging
4. Environment variable configuration

**Phase 1 (Next - Auth Server)**:
1. Authorization endpoint with PKCE
2. Token endpoint (authorization code + client credentials grants)
3. JWT token generation with RS256
4. User authentication (simple form)
5. Client management (static registration)

**Phase 2 (Resource Server)**:
1. JWT validation
2. Protected API endpoints
3. Scope-based access control
4. Token introspection logging

**Phase 3 (Client App)**:
1. Web UI for flow initiation
2. Authorization code flow with PKCE
3. Token display and inspection
4. API call demonstrations

**Phase 4 (Advanced)**:
1. Refresh token rotation
2. Token revocation
3. HTTPS/TLS support
4. Additional grant types (implicit, password - with warnings)

### Constitution Compliance

✅ **Docker-First Development**: All services containerized with health checks  
✅ **Educational Clarity**: Python readability + verbose JSON logging + comments allowed  
✅ **Security by Default**: PKCE, JWT RS256, env vars, future HTTPS  
✅ **Service Isolation**: 4 separate containers, HTTP-only communication  
✅ **Observable Flows**: Structured logging at every OAuth2 step  

### Next Steps

1. **Update plan.md** with technical decisions from this research
2. **Create data-model.md** with detailed database schema
3. **Create contracts/** with API specifications for each service
4. **Create quickstart.md** with step-by-step getting started guide
5. **Begin implementation** following the phased approach above

---

**Research Complete**: 2025-10-25  
**Approved For**: Implementation planning (Phase 1)  
**Technical Stack Locked**: Python + Flask + Authlib + PostgreSQL + JWT
