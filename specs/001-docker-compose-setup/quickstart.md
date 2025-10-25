# OAuth2 Learning Platform - Quick Start Guide

## Prerequisites

- **Docker** (v20.10+): `docker --version`
- **Docker Compose** (v2.0+): `docker compose version`
- **Git**: For cloning the repository
- **Neovim** with **Kulala plugin**: For testing OAuth2 flows
- **Web Browser**: For OAuth2 authorization consent pages only

## Kulala Setup (Neovim)

### Installation

**Using lazy.nvim:**
```lua
{
  'mistweaverco/kulala.nvim',
  config = function()
    require('kulala').setup()
  end
}
```

**Using packer.nvim:**
```lua
use {
  'mistweaverco/kulala.nvim',
  config = function()
    require('kulala').setup()
  end
}
```

### Key Bindings

Add to your Neovim config:
```lua
vim.keymap.set('n', '<leader>r', ':lua require("kulala").run()<CR>', { desc = "Execute HTTP request" })
vim.keymap.set('n', '<leader>Ru', ':lua require("kulala").show_auth()<CR>', { desc = "Authentication Manager" })
vim.keymap.set('n', '<leader>Rt', ':lua require("kulala").toggle_view()<CR>', { desc = "Toggle response view" })
```

**Default keybindings:**
- `<leader>r` - Execute request under cursor
- `<leader>Ru` - Open Authentication Manager (OAuth2)
- `<leader>Rt` - Toggle response view
- `<leader>Rv` - Jump to request/response view

## Quick Start (5 Minutes)

### 1. Start All Services

```bash
docker compose up -d
```

This starts:
- PostgreSQL database on `localhost:5432`
- Authorization Server on `http://localhost:9000`
- Resource Server on `http://localhost:9001`
- Client App on `http://localhost:9002` (minimal OAuth2 callback handler)

### 2. Verify Services Are Running

```bash
docker compose ps
```

All services should show `Up` status.

### 3. Check Health Endpoints

Open the test file in Neovim:
```bash
nvim specs/001-docker-compose-setup/contracts/oauth2-flows.http
```

Navigate to the "HEALTH CHECKS" section and execute each request with `<leader>r`:
- Authorization Server health check
- Resource Server health check
- Client App health check

Each should return `{"status": "healthy"}`.

### 4. View Educational Logs

Watch all logs with educational annotations:

```bash
docker compose logs -f
```

Or view individual service logs:

```bash
docker compose logs -f authorization-server
docker compose logs -f resource-server
```

## Testing OAuth2 Flows with Kulala

All testing is done via Kulala in Neovim using `.http` files.

### Flow 1: Client Credentials (Machine-to-Machine)

**Fully automated - no browser required!**

**In Neovim:**
1. Open `specs/001-docker-compose-setup/contracts/oauth2-flows.http`
2. Navigate to "FLOW 1: CLIENT CREDENTIALS"
3. Place cursor on any request that uses `{{$auth.token("client-credentials")}}`
4. Press `<leader>r` to execute

**What happens:**
- Kulala automatically authenticates using client credentials
- Gets access token from authorization server
- Injects token into request
- Shows response

**Example requests:**
```http
### Call protected API
GET {{resourceServer}}/api/public
Authorization: Bearer {{$auth.token("client-credentials")}}
```

**In the logs, observe:**
- `[CLIENT_AUTH]` Client authentication
- `[TOKEN_ISSUED]` Token issued without user context
- `[TOKEN_VALIDATED]` Token validation on Resource Server

---

### Flow 2: Authorization Code with PKCE (User Authorization)

**Semi-automated - browser step for consent, Kulala handles everything else!**

**In Neovim:**
1. Open `specs/001-docker-compose-setup/contracts/oauth2-flows.http`
2. Navigate to "FLOW 2: AUTHORIZATION CODE WITH PKCE"
3. Place cursor on any request that uses `{{$auth.token("authorization-code")}}`
4. Press `<leader>Ru` to open Authentication Manager
5. Select "authorization-code" configuration
6. Kulala automatically:
   - Generates PKCE `code_challenge` and `code_verifier`
   - Opens browser to `http://localhost:9000/oauth/authorize`
   - Waits for you to login and grant consent
7. In browser:
   - Login with `alice` / `alice123` (first time only - session lasts 1 hour)
   - Grant consent for requested scopes
   - Kulala automatically receives callback and exchanges code for token
8. Back in Neovim, press `<leader>r` to execute request

**Session behavior:**
- First authorization request: You'll login and grant consent
- Subsequent authorization requests (within 1 hour): You'll only grant consent (already logged in via session cookie)
- After 1 hour: Session expires, you'll need to login again

**Example requests:**
```http
### Call profile endpoint (requires profile scope)
GET {{resourceServer}}/api/profile
Authorization: Bearer {{$auth.token("authorization-code")}}

### Call email endpoint (requires email scope)
GET {{resourceServer}}/api/email
Authorization: Bearer {{$auth.token("authorization-code")}}
```

**In the logs, observe:**
- `[OAUTH2_FLOW]` Request validation and PKCE challenge
- `[USER_AUTH]` User authentication flow
- `[CONSENT]` Consent decision
- `[TOKEN_ISSUED]` Token exchange with PKCE verification
- `[RESOURCE_ACCESS]` Token used to access Resource Server

**Token refresh:**
- Kulala handles token refresh automatically
- When access token expires, Kulala uses refresh token
- All happens transparently - just keep executing requests

---

### Flow 3: Different Scopes

Test scope enforcement with limited scopes:

**In Neovim:**
1. Navigate to "FLOW 3: AUTHORIZATION CODE - Profile Only Scope"
2. This uses `authorization-code-profile-only` config (profile scope only, no email)
3. Execute profile endpoint request - works ✓
4. Execute email endpoint request - fails with 403 Forbidden ✗

**Example:**
```http
### This works (profile scope granted)
GET {{resourceServer}}/api/profile
Authorization: Bearer {{$auth.token("authorization-code-profile-only")}}

### This fails (email scope not granted)
GET {{resourceServer}}/api/email
Authorization: Bearer {{$auth.token("authorization-code-profile-only")}}
```

---

### Token Management

**Introspection:**
```http
POST {{authServer}}/oauth/introspect
Content-Type: application/x-www-form-urlencoded
Authorization: Basic {{serviceClientId}}:{{serviceClientSecret}}

token={{$auth.token("client-credentials")}}
```

**Revocation:**
```http
POST {{authServer}}/oauth/revoke
Content-Type: application/x-www-form-urlencoded
Authorization: Basic {{serviceClientId}}:{{serviceClientSecret}}

token={{$auth.token("client-credentials")}}
&token_type_hint=access_token
```

---

### Error Scenarios

Learn how OAuth2 fails by testing error cases:

**In Neovim:**
Navigate to "ERROR SCENARIOS (Educational)" section and execute:

```http
### Error: Missing authorization header
GET {{resourceServer}}/api/profile

### Error: Invalid token
GET {{resourceServer}}/api/profile
Authorization: Bearer invalid_token_here

### Error: Wrong scope
GET {{resourceServer}}/api/email
Authorization: Bearer {{$auth.token("client-credentials")}}

### Error: Invalid client credentials
POST {{authServer}}/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
&client_id=invalid-client
&client_secret=wrong-secret
&scope=read:api
```

---

## OAuth2 Configuration Files

### http-client.env.json

Located at `specs/001-docker-compose-setup/contracts/http-client.env.json`

**Environment variables:**
```json
{
  "dev": {
    "authServer": "http://localhost:9000",
    "resourceServer": "http://localhost:9001",
    "serviceClientId": "service-client",
    "testUser": "alice"
  }
}
```

**OAuth2 configurations:**
```json
{
  "$auth": {
    "client-credentials": {
      "type": "oauth2",
      "grantType": "client_credentials",
      "tokenUrl": "http://localhost:9000/oauth/token",
      "clientId": "service-client",
      "clientSecret": "service-secret",
      "scope": "read:api"
    },
    "authorization-code": {
      "type": "oauth2",
      "grantType": "authorization_code",
      "authorizationUrl": "http://localhost:9000/oauth/authorize",
      "tokenUrl": "http://localhost:9000/oauth/token",
      "clientId": "web-client",
      "clientSecret": "web-secret",
      "redirectUri": "http://localhost:9002/callback",
      "scope": "profile email",
      "pkce": true
    }
  }
}
```

**To add new OAuth2 configurations:**
1. Edit `http-client.env.json`
2. Add new entry to `$auth` object
3. Use in `.http` files: `{{$auth.token("your-config-name")}}`

---

## Default Test Users

The database is seeded with test data on first startup:

### Users
| Username | Password | Email | Scopes Available |
|----------|----------|-------|------------------|
| `alice` | `alice123` | alice@example.com | profile, email |
| `bob` | `bob123` | bob@example.com | profile, email |

### OAuth2 Clients
| Client ID | Client Secret | Redirect URI | Grant Types |
|-----------|---------------|--------------|-------------|
| `web-client` | `web-secret` | http://localhost:9002/callback | authorization_code, refresh_token |
| `service-client` | `service-secret` | _(none)_ | client_credentials |

---

## Kulala Workflow

### Typical Session

```
1. nvim oauth2-flows.http
2. Navigate to "HEALTH CHECKS" section
3. Execute health checks (<leader>r on each request)
4. Navigate to "FLOW 1: CLIENT CREDENTIALS"
5. Execute requests to see machine-to-machine flow
6. Navigate to "FLOW 2: AUTHORIZATION CODE WITH PKCE"
7. Press <leader>Ru to authenticate (opens browser)
8. Login as alice/alice123, grant consent
9. Execute profile/email requests
10. Experiment with error scenarios
```

### Viewing Responses

- **Toggle response view**: `<leader>Rt`
- **Response appears** in split window
- **View headers** and body
- **Copy values** for manual testing

### Managing OAuth2 Tokens

- **Authentication Manager**: `<leader>Ru`
- **View stored tokens** for each configuration
- **Re-authenticate** if needed
- **Tokens stored** in `http-client.private.env.json` (gitignored)

---

## Observing Educational Logs

All services emit structured JSON logs with educational prefixes:

### Key Log Prefixes

- `[OAUTH2_FLOW]` - OAuth2 protocol steps
- `[USER_AUTH]` - User authentication events
- `[CONSENT]` - User consent decisions
- `[TOKEN_ISSUED]` - Token creation
- `[TOKEN_VALIDATED]` - Token validation on Resource Server
- `[PKCE_GENERATED]` - PKCE code generation
- `[PKCE_VERIFIED]` - PKCE verification
- `[SCOPE_ENFORCED]` - Scope enforcement decisions
- `[CLIENT_AUTH]` - Client authentication

### Example Log Entry

```json
{
  "timestamp": "2025-10-25T12:34:56Z",
  "level": "INFO",
  "service": "authorization-server",
  "message": "[OAUTH2_FLOW] Authorization request validated",
  "data": {
    "client_id": "web-client",
    "scopes_requested": ["profile", "email"],
    "pkce_method": "S256",
    "redirect_uri": "http://localhost:9002/callback"
  }
}
```

### Watching Logs While Testing

**Terminal 1** (Neovim with oauth2-flows.http):
```
Execute requests with <leader>r
```

**Terminal 2** (Docker logs):
```bash
docker compose logs -f | grep -E '\[(OAUTH2|TOKEN|PKCE|CONSENT)\]'
```

---

## Advanced Testing

### Manual PKCE Flow (Learning)

Want to understand PKCE internals? See "ADVANCED: Manual PKCE Flow" section in `oauth2-flows.http`:

1. Generate `code_verifier` and `code_challenge` manually
2. Build authorization URL manually
3. Exchange code with `code_verifier`
4. Observe PKCE validation in logs

### Direct Server Access

Bypass client app and talk directly to servers:

```http
### Direct: Get token from auth server
POST {{authServer}}/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
&client_id=service-client
&client_secret=service-secret
&scope=read:api

### Direct: Call resource server
GET {{resourceServer}}/api/profile
Authorization: Bearer {{directToken.response.body.access_token}}
```

### Token Expiration Testing

1. Get access token
2. Note `expires_in` value (default: 900 seconds / 15 minutes)
3. Wait for expiration
4. Try to use token (should get 401)
5. Observe automatic refresh by Kulala (or manual refresh in "TOKEN REFRESH" section)

---

## Inspecting Database

Connect to PostgreSQL to view stored data:

```bash
docker compose exec db psql -U oauth_user -d oauth_db
```

Useful queries:

```sql
-- View all OAuth2 clients
SELECT * FROM oauth2_clients;

-- View all users
SELECT * FROM users;

-- View active tokens
SELECT * FROM oauth2_tokens WHERE revoked = false;

-- View authorization codes
SELECT * FROM oauth2_authorization_codes WHERE expires_at > NOW();

-- View consent grants
SELECT * FROM oauth2_consents;
```

---

## Troubleshooting

### Services Won't Start

**Check logs:**
```bash
docker compose logs
```

**Common issues:**
- Port already in use: Change ports in `docker-compose.yml`
- Database migration failed: Check database logs

### Can't Execute Requests in Kulala

**Verify Kulala is installed:**
```vim
:lua print(require('kulala'))
```

**Check keybindings:**
```vim
:nmap <leader>r
```

**Ensure file type is correct:**
File should have `.http` extension and Kulala should recognize it.

### OAuth2 Authentication Fails

**Check browser opened:**
- Kulala should automatically open browser for auth code flow
- If not, check terminal for URL and open manually

**Check callback received:**
- Browser should redirect to `http://localhost:9002/callback`
- Check client app logs for callback events

**Re-authenticate:**
- Press `<leader>Ru` → select config → authenticate again

### Token Validation Fails

**Common causes:**
1. **Expired token**: Kulala auto-refreshes, but check `expires_in`
2. **Wrong audience**: Check `aud` claim in token
3. **Token revoked**: Check database
4. **Wrong scope**: Check `scope` in token vs. endpoint requirements

**Debug with introspect:**
Execute introspection request in `oauth2-flows.http`

### Database Issues

**Reset database:**
```bash
docker compose down -v  # WARNING: Deletes all data
docker compose up -d
```

---

## Stopping the System

**Stop all services (preserves data):**
```bash
docker compose down
```

**Stop and remove all data:**
```bash
docker compose down -v
```

---

## Next Steps

After getting familiar with the basic flows:

1. **Modify token lifetimes** - Edit Authorization Server config
2. **Add custom scopes** - Define new scopes and test enforcement
3. **Add new OAuth2 clients** - Register clients with different configurations
4. **Test all error scenarios** - Understand failure modes
5. **Implement refresh token rotation** - Observe in logs
6. **Add HTTPS** - Generate certificates and update configs

---

## Learning Resources

As you explore, pay attention to:

- **OAuth2 Specification:** [RFC 6749](https://tools.ietf.org/html/rfc6749)
- **PKCE Extension:** [RFC 7636](https://tools.ietf.org/html/rfc7636)
- **Token Introspection:** [RFC 7662](https://tools.ietf.org/html/rfc7662)
- **Token Revocation:** [RFC 7009](https://tools.ietf.org/html/rfc7009)
- **JWT Tokens:** [RFC 7519](https://tools.ietf.org/html/rfc7519)
- **Kulala Documentation:** [https://kulala.mwco.app](https://kulala.mwco.app)

The educational logs reference these RFCs to help you map implementation to specification.
