# OAuth2 Testing Guide

## Quick Start

All services are running on ports 8000, 8001, 8002.

```bash
# Check services are healthy
curl http://localhost:8000/health
curl http://localhost:8001/health
```

## Flow 1: Client Credentials (Machine-to-Machine)

### Get Access Token
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=service-client&client_secret=service-secret&scope=read:api"
```

### Introspect Token
```bash
TOKEN="your_access_token_here"
curl -X POST http://localhost:8000/oauth/introspect \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=$TOKEN&client_id=service-client&client_secret=service-secret"
```

### Call Protected API
```bash
curl http://localhost:8001/api/public \
  -H "Authorization: Bearer $TOKEN"
```

### Revoke Token
```bash
curl -X POST http://localhost:8000/oauth/revoke \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "token=$TOKEN&client_id=service-client&client_secret=service-secret&token_type_hint=access_token"
```

## Flow 2: Authorization Code (User Authorization)

### Browser Testing
1. Visit http://localhost:8002/
2. Click "Login with OAuth"
3. Login with: `alice` / `password123`
4. Grant consent for scopes: `profile`, `email`
5. View tokens on callback page

### Manual Testing Steps
```bash
# 1. Build authorization URL (open in browser)
http://localhost:8000/authorize?response_type=code&client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile%20email&state=random123&code_challenge=YOUR_CODE_CHALLENGE&code_challenge_method=S256

# 2. After login and consent, you'll get redirected with a code
# http://localhost:8002/callback?code=AUTHORIZATION_CODE&state=random123

# 3. Exchange code for token
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code&code=AUTHORIZATION_CODE&client_id=web-client&client_secret=web-secret&redirect_uri=http://localhost:8002/callback&code_verifier=YOUR_CODE_VERIFIER"
```

### Test Protected Endpoints
```bash
ACCESS_TOKEN="your_access_token_from_above"

# Profile endpoint (requires 'profile' scope)
curl http://localhost:8001/api/profile \
  -H "Authorization: Bearer $ACCESS_TOKEN"

# Email endpoint (requires 'email' scope)
curl http://localhost:8001/api/email \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

## Flow 3: Refresh Token

```bash
REFRESH_TOKEN="your_refresh_token_from_authorization_code_flow"

curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token&refresh_token=$REFRESH_TOKEN&client_id=web-client&client_secret=web-secret"
```

## Kulala HTTP Testing (Neovim)

The HTTP test file is located at:
```
/home/khanr/oauth/specs/001-docker-compose-setup/contracts/oauth2-flows.http
```

### Steps:
1. Open file in Neovim
2. Place cursor on any request
3. Press `<leader>r` to execute
4. For OAuth2 flows with auth manager:
   - Press `<leader>Ru` to open Authentication Manager
   - Select the flow configuration
   - Follow automatic flow

## Test Users

- **alice** / **password123**
- **bob** / **password123**

## Test Clients

### Web Client (Authorization Code)
- Client ID: `web-client`
- Client Secret: `web-secret`
- Redirect URI: `http://localhost:8002/callback`
- Scopes: `profile`, `email`

### Service Client (Client Credentials)
- Client ID: `service-client`
- Client Secret: `service-secret`
- Scopes: `read:api`

## Implemented Endpoints

### Authorization Server (port 8000)
- `GET /authorize` - Authorization endpoint
- `POST /token` - Token endpoint (3 grant types)
- `POST /oauth/introspect` - Token introspection
- `POST /oauth/revoke` - Token revocation
- `GET /login` - Login page
- `POST /login` - Login submission
- `GET /consent` - Consent page
- `POST /consent` - Consent submission

### Resource Server (port 8001)
- `GET /api/public` - Public endpoint (any authenticated user/client)
- `GET /api/profile` - Profile endpoint (requires `profile` scope)
- `GET /api/email` - Email endpoint (requires `email` scope)

### Client App (port 8002)
- `GET /` - Home page with OAuth login
- `GET /callback` - OAuth callback handler

## Logs

```bash
# View logs
docker logs oauth_authorization_server
docker logs oauth_resource_server
docker logs oauth_client_app

# Follow logs
docker logs -f oauth_authorization_server
```

## Troubleshooting

### Rebuild containers
```bash
cd /home/khanr/oauth
docker compose down
docker compose up -d --build
```

### Check container status
```bash
docker ps
docker compose ps
```

### Reset database
```bash
docker compose down -v
docker compose up -d
```
