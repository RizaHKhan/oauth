CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

CREATE TABLE oauth2_clients (
    client_id VARCHAR(48) PRIMARY KEY,
    client_secret VARCHAR(120) NOT NULL,
    client_name VARCHAR(100) NOT NULL,
    grant_types TEXT[] NOT NULL DEFAULT '{}',
    redirect_uris TEXT[] NOT NULL DEFAULT '{}',
    response_types TEXT[] NOT NULL DEFAULT '{}',
    scope TEXT,
    token_endpoint_auth_method VARCHAR(48) DEFAULT 'client_secret_post',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE oauth2_authorization_codes (
    id SERIAL PRIMARY KEY,
    code VARCHAR(120) UNIQUE NOT NULL,
    client_id VARCHAR(48) NOT NULL REFERENCES oauth2_clients(client_id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    redirect_uri TEXT NOT NULL,
    scope TEXT,
    code_challenge VARCHAR(128),
    code_challenge_method VARCHAR(10),
    nonce VARCHAR(120),
    auth_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_authz_code ON oauth2_authorization_codes(code);
CREATE INDEX idx_authz_client ON oauth2_authorization_codes(client_id);
CREATE INDEX idx_authz_expires ON oauth2_authorization_codes(expires_at);

CREATE TABLE oauth2_tokens (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(48) NOT NULL REFERENCES oauth2_clients(client_id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    token_type VARCHAR(40) DEFAULT 'Bearer',
    access_token TEXT UNIQUE NOT NULL,
    refresh_token TEXT UNIQUE,
    scope TEXT,
    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    access_token_expires_at TIMESTAMP NOT NULL,
    refresh_token_expires_at TIMESTAMP,
    revoked BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_tokens_access ON oauth2_tokens(access_token);
CREATE INDEX idx_tokens_refresh ON oauth2_tokens(refresh_token);
CREATE INDEX idx_tokens_client ON oauth2_tokens(client_id);
CREATE INDEX idx_tokens_user ON oauth2_tokens(user_id);
CREATE INDEX idx_tokens_expires ON oauth2_tokens(access_token_expires_at);

CREATE TABLE oauth2_consents (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    client_id VARCHAR(48) NOT NULL REFERENCES oauth2_clients(client_id) ON DELETE CASCADE,
    scopes TEXT[] NOT NULL DEFAULT '{}',
    granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    UNIQUE(user_id, client_id)
);

CREATE INDEX idx_consent_user ON oauth2_consents(user_id);
CREATE INDEX idx_consent_client ON oauth2_consents(client_id);
