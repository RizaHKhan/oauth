# Client Application API Contract

**Service**: Client Application  
**Base URL**: `http://localhost:9002`  
**Version**: 1.0.0  
**Purpose**: Minimal OAuth2 consent UI for authorization code flow

**Testing Method**: Kulala (Neovim) with `.http` files - see `oauth2-flows.http`

---

## Role in OAuth2 Flows

The client application serves **minimal UI** for OAuth2:
- **Authorization Code Flow**: Receives OAuth2 callbacks from authorization server
- **Direct Testing**: All other testing via Kulala talking directly to auth/resource servers

**NOT a full web application** - just the OAuth2 callback handler needed for auth code flow.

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
  "service": "client-app",
  "version": "1.0.0",
  "timestamp": "2025-10-25T14:30:00Z"
}
```

---

### 2. OAuth Callback

**Endpoint**: `GET /callback`  
**Description**: Receives authorization code from authorization server  
**Authentication**: None  
**Content-Type**: `text/html`

**Query Parameters**:
```
code=AUTH_CODE_HERE (if successful)
state=random_state_xyz
error=error_code (if failed)
error_description=Error+description (if failed)
```

**Success Response** (200 OK):
```html
<!DOCTYPE html>
<html>
<head>
    <title>OAuth2 Authorization Success</title>
    <style>
        body { font-family: monospace; max-width: 800px; margin: 50px auto; }
        .success { color: green; }
        .code { background: #f4f4f4; padding: 10px; border-radius: 4px; }
    </style>
</head>
<body>
    <h1 class="success">✓ Authorization Successful</h1>
    
    <h2>Authorization Code</h2>
    <div class="code">abc123def456</div>
    <p><small>This code will be automatically exchanged for tokens by Kulala</small></p>
    
    <h2>State</h2>
    <div class="code">random_state_xyz</div>
    
    <h2>What Happened</h2>
    <ol>
        <li>You authorized the application at the authorization server</li>
        <li>Authorization server redirected you here with an authorization code</li>
        <li>Kulala will automatically exchange this code for tokens</li>
    </ol>
    
    <p><strong>You can close this window and return to Neovim</strong></p>
</body>
</html>
```

**Error Response** (200 OK):
```html
<!DOCTYPE html>
<html>
<head>
    <title>OAuth2 Authorization Failed</title>
    <style>
        body { font-family: monospace; max-width: 800px; margin: 50px auto; }
        .error { color: red; }
        .code { background: #f4f4f4; padding: 10px; border-radius: 4px; }
    </style>
</head>
<body>
    <h1 class="error">✗ Authorization Failed</h1>
    
    <h2>Error</h2>
    <div class="code">access_denied</div>
    
    <h2>Error Description</h2>
    <div class="code">User denied the authorization request</div>
    
    <p><strong>You can close this window and try again from Neovim</strong></p>
</body>
</html>
```

**Educational Logging - Callback Received**:
```json
{
  "event": "callback_received",
  "code": "abc123...def456",
  "state": "random_state_xyz",
  "timestamp": "2025-10-25T14:41:00Z"
}
```

---

### 3. Home Page (Optional)

**Endpoint**: `GET /`  
**Description**: Simple landing page explaining the setup  
**Authentication**: None  
**Content-Type**: `text/html`

**Response** (200 OK):
```html
<!DOCTYPE html>
<html>
<head>
    <title>OAuth2 Learning Environment</title>
    <style>
        body { font-family: monospace; max-width: 800px; margin: 50px auto; }
        code { background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }
        pre { background: #f4f4f4; padding: 15px; border-radius: 4px; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>OAuth2 Learning Environment</h1>
    
    <h2>Testing with Kulala (Neovim)</h2>
    <p>This environment is designed for testing OAuth2 flows with Kulala.</p>
    
    <h3>Quick Start</h3>
    <pre>
# 1. Open oauth2-flows.http in Neovim
nvim specs/001-docker-compose-setup/contracts/oauth2-flows.http

# 2. Place cursor on any request
# 3. Press &lt;leader&gt;r to execute
# 4. For OAuth2 flows, press &lt;leader&gt;Ru to authenticate
    </pre>
    
    <h3>Available Services</h3>
    <ul>
        <li><strong>Authorization Server:</strong> <code>http://localhost:9000</code></li>
        <li><strong>Resource Server:</strong> <code>http://localhost:9001</code></li>
        <li><strong>This Service (Client):</strong> <code>http://localhost:9002</code></li>
    </ul>
    
    <h3>OAuth2 Flows Available</h3>
    <ul>
        <li><strong>Client Credentials:</strong> Machine-to-machine authentication</li>
        <li><strong>Authorization Code (PKCE):</strong> User authorization with consent</li>
    </ul>
    
    <h3>Test Credentials</h3>
    <ul>
        <li><strong>Username:</strong> <code>alice</code></li>
        <li><strong>Password:</strong> <code>alice123</code></li>
    </ul>
    
    <p><small>This page is for reference only. All testing is done via Kulala in Neovim.</small></p>
</body>
</html>
```

---

## Session Management

**None** - This is a stateless callback handler. Kulala manages all OAuth2 state.

---

## Environment Variables

```bash
# Server Configuration
CLIENT_APP_PORT=9002
CLIENT_APP_HOST=0.0.0.0

# OAuth2 Configuration (for logging/display only)
CLIENT_ID=web-client
REDIRECT_URI=http://localhost:9002/callback

# Logging
LOG_LEVEL=DEBUG
LOG_FORMAT=json
```

---

## Security Considerations

### Callback Handler
- **Minimal processing**: Just displays code and state
- **No token exchange**: Kulala handles this automatically
- **No session storage**: Stateless handler
- **XSS safe**: All user input HTML-escaped

### CORS
- **Not needed**: No browser JavaScript making requests
- **Callback only**: Just receives GET redirect from auth server

### State Validation
- **Handled by Kulala**: Client app doesn't validate state
- **Authorization server validates**: On token exchange

---

## Educational Logging

### Callback Events

```json
{
  "event": "callback_received",
  "type": "success",
  "code_present": true,
  "state": "random_state_xyz",
  "timestamp": "2025-10-25T14:41:00Z"
}
```

```json
{
  "event": "callback_received",
  "type": "error",
  "error": "access_denied",
  "error_description": "User denied authorization",
  "timestamp": "2025-10-25T14:41:30Z"
}
```

---

## Testing

### Manual Testing

```bash
# Check health
curl http://localhost:9002/health

# Check home page
curl http://localhost:9002/

# Simulate callback (won't work - needs real auth flow)
curl "http://localhost:9002/callback?code=abc123&state=xyz"
```

### With Kulala

See `oauth2-flows.http` - Kulala automatically:
1. Generates PKCE parameters
2. Opens browser to authorization URL
3. Receives callback at this client app
4. Exchanges code for tokens
5. Stores tokens for subsequent requests
