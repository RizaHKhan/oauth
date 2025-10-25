# Kulala HTTP Client Setup for OAuth2

## Problem Identified

The Kulala OAuth2 configuration was set to redirect to the **client app's** callback URL (`http://localhost:8002/callback`), which caused:

1. Kulala opens browser for authorization
2. User logs in and grants consent  
3. Auth server redirects to client app callback
4. **Client app** receives callback first and tries to exchange code (using wrong PKCE verifier)
5. Code is consumed and invalidated
6. **Kulala** never receives the callback
7. Flow fails with `invalid_grant`

## Solution

Kulala needs its own redirect URL where it starts a temporary HTTP server to receive the OAuth callback.

### Updated Configuration

**File**: `specs/001-docker-compose-setup/contracts/http-client.env.json`

```json
{
  "authorization-code": {
    "Redirect URL": "http://localhost:9999"  // Changed from http://localhost:8002/callback
  },
  "authorization-code-profile-only": {
    "Redirect URL": "http://localhost:9999"  // Changed from http://localhost:8002/callback
  }
}
```

### Registered Redirect URIs

The `web-client` OAuth client now accepts three redirect URIs:

1. `http://localhost:8002/callback` - For the web client app (browser-based flow)
2. `http://client-app:8002/callback` - For the web client app (Docker network)
3. `http://localhost:9999` - For Kulala HTTP client testing

## Usage with Kulala

1. Open `specs/001-docker-compose-setup/contracts/oauth2-flows.http` in Neovim
2. Place cursor on a request that uses `{{$auth.token("authorization-code")}}`
3. Press `<leader>Ru` to open Authentication Manager
4. Select "authorization-code" configuration
5. Kulala will:
   - Start local HTTP server on `http://localhost:9999`
   - Generate PKCE code_challenge and code_verifier
   - Open browser to authorization server
   - Wait for callback on port 9999
   - Automatically exchange code for token
   - Store token for subsequent requests

## Testing

### Test with Kulala
Use the requests in `oauth2-flows.http`:

```http
GET {{resourceServer}}/api/profile
Authorization: Bearer {{$auth.token("authorization-code")}}
```

### Test Client App Flow  
Visit http://localhost:8002 and use the "Login with OAuth2" button.

Both flows work independently without interfering with each other.

## Architecture

```
┌─────────────────┐     ┌──────────────────────┐
│  Kulala Client  │────▶│  Auth Server         │
│  (port 9999)    │     │  (localhost:8000)    │
└─────────────────┘     └──────────────────────┘
                                 │
                                 ▼
┌─────────────────┐     ┌──────────────────────┐
│  Browser        │────▶│  Client Web App      │
│  (any port)     │     │  (localhost:8002)    │
└─────────────────┘     └──────────────────────┘
```

**Key Point**: Each OAuth client (Kulala, Web App) has its own redirect URI and manages its own PKCE flow independently.
