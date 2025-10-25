# Data Model: OAuth2 Learning Infrastructure

**Feature**: 001-docker-compose-setup  
**Database**: PostgreSQL 15  
**ORM**: SQLAlchemy 2.0+  
**Date**: 2025-10-25

## Schema Overview

This data model implements the core OAuth2 entities required for authorization server functionality, user management, and token lifecycle tracking. The schema prioritizes educational clarity while maintaining production-relevant patterns.

---

## Entity Relationship Diagram

```
┌─────────────┐         ┌──────────────────┐
│   users     │         │ oauth2_clients   │
│─────────────│         │──────────────────│
│ id (PK)     │         │ client_id (PK)   │
│ username    │         │ client_secret    │
│ email       │         │ client_name      │
│ password    │         │ grant_types[]    │
│ created_at  │         │ redirect_uris[]  │
└──────┬──────┘         │ scopes           │
       │                │ created_at       │
       │                └────────┬─────────┘
       │                         │
       │    ┌────────────────────┴────────────────────┐
       │    │                                          │
       ├────▼──────────────────┐         ┌────────────▼─────────────┐
       │ oauth2_authorization  │         │  oauth2_tokens           │
       │  _codes               │         │──────────────────────────│
       │───────────────────────│         │ id (PK)                  │
       │ code (PK)             │         │ client_id (FK)           │
       │ client_id (FK)        │         │ user_id (FK)             │
       │ user_id (FK)          │         │ token_type               │
       │ redirect_uri          │         │ access_token             │
       │ scope                 │         │ refresh_token            │
       │ code_challenge        │         │ scope                    │
       │ code_challenge_method │         │ issued_at                │
       │ expires_at            │         │ access_token_expires_at  │
       │ used                  │         │ refresh_token_expires_at │
       └───────────────────────┘         │ revoked                  │
                                         └──────────────────────────┘
       │                         
       └────▼──────────────────┐
            │ oauth2_consents  │
            │──────────────────│
            │ id (PK)          │
            │ user_id (FK)     │
            │ client_id (FK)   │
            │ scopes[]         │
            │ granted_at       │
            │ expires_at       │
            └──────────────────┘
```

---

## Table Definitions

### 1. users

Stores user accounts for authentication and resource ownership.

```sql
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
```

**SQLAlchemy Model**:
```python
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def set_password(self, password):
        """Hash and store password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'
```

**Educational Notes**:
- Passwords are hashed using werkzeug's PBKDF2-based hashing
- `is_active` allows for user deactivation without deletion
- Timestamps track account creation and modifications
- Indexes on username and email optimize login queries

**Sample Data**:
```python
# Initial seed data for learning
demo_user = User(
    username='alice',
    email='alice@example.com',
    is_active=True
)
demo_user.set_password('password123')
```

---

### 2. oauth2_clients

Stores registered OAuth2 client applications.

```sql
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
```

**SQLAlchemy Model**:
```python
from sqlalchemy import Column, String, ARRAY, Text, DateTime
from sqlalchemy.sql import func
import secrets

class OAuth2Client(db.Model):
    __tablename__ = 'oauth2_clients'
    
    client_id = Column(String(48), primary_key=True)
    client_secret = Column(String(120), nullable=False)
    client_name = Column(String(100), nullable=False)
    grant_types = Column(ARRAY(Text), nullable=False, default=[])
    redirect_uris = Column(ARRAY(Text), nullable=False, default=[])
    response_types = Column(ARRAY(Text), nullable=False, default=[])
    scope = Column(Text, default='')
    token_endpoint_auth_method = Column(String(48), default='client_secret_post')
    created_at = Column(DateTime, default=func.now())
    
    @staticmethod
    def generate_client_id():
        """Generate random client_id"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def generate_client_secret():
        """Generate random client_secret"""
        return secrets.token_urlsafe(48)
    
    def check_redirect_uri(self, redirect_uri):
        """Validate redirect_uri against registered URIs"""
        return redirect_uri in self.redirect_uris
    
    def check_grant_type(self, grant_type):
        """Validate grant_type against allowed types"""
        return grant_type in self.grant_types
    
    def __repr__(self):
        return f'<OAuth2Client {self.client_name}>'
```

**Educational Notes**:
- `grant_types` array allows multiple OAuth2 flows per client
- `redirect_uris` array supports multiple callback URLs
- `response_types` defines allowed response (e.g., 'code', 'token')
- PostgreSQL ARRAY type demonstrates database-native collections

**Sample Data** (hardcoded for educational clarity):
```python
# Web client for authorization code flow
web_client = OAuth2Client(
    client_id='web-client',
    client_secret='web-secret',
    client_name='Web Application Client',
    grant_types=['authorization_code', 'refresh_token'],
    redirect_uris=['http://localhost:9002/callback'],
    response_types=['code'],
    scope='profile email',
    token_endpoint_auth_method='client_secret_post'
)

# Service client for client credentials flow
service_client = OAuth2Client(
    client_id='service-client',
    client_secret='service-secret',
    client_name='Backend Service Client',
    grant_types=['client_credentials'],
    redirect_uris=[],
    response_types=[],
    scope='read:api write:api',
    token_endpoint_auth_method='client_secret_post'
)
```

**Note on Client Credential Strategy**:
- **Seed data uses hardcoded values** for ease of learning (simple to reference in docs, logs, and Kulala configs)
- **Random generation methods** (`generate_client_id()`, `generate_client_secret()`) remain in code for educational visibility
- **Future enhancement**: Optional `/admin/clients` endpoint for dynamic registration with random credentials (teaches client registration flow)

---

### 3. oauth2_authorization_codes

Stores temporary authorization codes for authorization code flow.

```sql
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
```

**SQLAlchemy Model**:
```python
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import secrets
from datetime import datetime, timedelta

class OAuth2AuthorizationCode(db.Model):
    __tablename__ = 'oauth2_authorization_codes'
    
    id = Column(Integer, primary_key=True)
    code = Column(String(120), unique=True, nullable=False, index=True)
    client_id = Column(String(48), ForeignKey('oauth2_clients.client_id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    redirect_uri = Column(Text, nullable=False)
    scope = Column(Text)
    code_challenge = Column(String(128))
    code_challenge_method = Column(String(10))
    nonce = Column(String(120))
    auth_time = Column(DateTime, default=func.now())
    expires_at = Column(DateTime, nullable=False, index=True)
    used = Column(Boolean, default=False)
    
    # Relationships
    client = relationship('OAuth2Client')
    user = relationship('User')
    
    @staticmethod
    def generate_code():
        """Generate random authorization code"""
        return secrets.token_urlsafe(64)
    
    def is_expired(self):
        """Check if code has expired"""
        return datetime.utcnow() > self.expires_at
    
    def __repr__(self):
        return f'<AuthorizationCode {self.code[:8]}... for {self.client_id}>'
```

**Educational Notes**:
- `code_challenge` and `code_challenge_method` support PKCE
- `used` flag prevents code reuse attacks
- Codes expire quickly (typically 10 minutes) per OAuth2 spec
- `nonce` supports OpenID Connect flows (future extension)
- Foreign key cascades ensure referential integrity

**Lifecycle**:
1. Created when user authorizes client
2. Exchanged for access token at `/token` endpoint
3. Marked as `used=true` after exchange
4. Expired codes cleaned up by scheduled job

---

### 4. oauth2_tokens

Stores issued access tokens and refresh tokens.

```sql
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
```

**SQLAlchemy Model**:
```python
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timedelta

class OAuth2Token(db.Model):
    __tablename__ = 'oauth2_tokens'
    
    id = Column(Integer, primary_key=True)
    client_id = Column(String(48), ForeignKey('oauth2_clients.client_id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'))
    token_type = Column(String(40), default='Bearer')
    access_token = Column(Text, unique=True, nullable=False, index=True)
    refresh_token = Column(Text, unique=True, index=True)
    scope = Column(Text)
    issued_at = Column(DateTime, default=func.now())
    access_token_expires_at = Column(DateTime, nullable=False, index=True)
    refresh_token_expires_at = Column(DateTime, index=True)
    revoked = Column(Boolean, default=False)
    
    # Relationships
    client = relationship('OAuth2Client')
    user = relationship('User')
    
    def is_access_token_expired(self):
        """Check if access token has expired"""
        return datetime.utcnow() > self.access_token_expires_at
    
    def is_refresh_token_expired(self):
        """Check if refresh token has expired"""
        if not self.refresh_token_expires_at:
            return True
        return datetime.utcnow() > self.refresh_token_expires_at
    
    def is_valid(self):
        """Check if token is valid (not expired and not revoked)"""
        return not self.revoked and not self.is_access_token_expired()
    
    def revoke(self):
        """Revoke this token"""
        self.revoked = True
    
    def __repr__(self):
        return f'<OAuth2Token {self.access_token[:16]}... for {self.client_id}>'
```

**Educational Notes**:
- Access tokens stored as JWT strings (generated elsewhere, stored here for tracking)
- Refresh tokens are opaque random strings
- `user_id` nullable for client_credentials grants (machine-to-machine)
- `revoked` flag supports token revocation endpoint
- Separate expiration times for access vs refresh tokens
- Indexes optimize token lookup during validation

**Token Lifecycle**:
1. Created when authorization code exchanged or client credentials used
2. Access token used for API requests (short-lived: 15 minutes)
3. Refresh token used to obtain new access token (long-lived: 30 days)
4. Revoked when user logs out or token explicitly revoked

**Example Data**:
```python
token = OAuth2Token(
    client_id='demo-client-id',
    user_id=1,
    token_type='Bearer',
    access_token='eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...',
    refresh_token=secrets.token_urlsafe(48),
    scope='read:profile write:profile',
    access_token_expires_at=datetime.utcnow() + timedelta(minutes=15),
    refresh_token_expires_at=datetime.utcnow() + timedelta(days=30),
    revoked=False
)
```

---

### 5. oauth2_consents

Stores user consent records for clients.

```sql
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
```

**SQLAlchemy Model**:
```python
from sqlalchemy import Column, Integer, String, ARRAY, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

class OAuth2Consent(db.Model):
    __tablename__ = 'oauth2_consents'
    __table_args__ = (
        UniqueConstraint('user_id', 'client_id', name='uq_user_client_consent'),
    )
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    client_id = Column(String(48), ForeignKey('oauth2_clients.client_id', ondelete='CASCADE'), nullable=False, index=True)
    scopes = Column(ARRAY(Text), nullable=False, default=[])
    granted_at = Column(DateTime, default=func.now())
    expires_at = Column(DateTime)
    
    # Relationships
    user = relationship('User')
    client = relationship('OAuth2Client')
    
    def is_expired(self):
        """Check if consent has expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at
    
    def has_scope(self, scope):
        """Check if consent includes specific scope"""
        return scope in self.scopes
    
    def __repr__(self):
        return f'<Consent user={self.user_id} client={self.client_id}>'
```

**Educational Notes**:
- Unique constraint ensures one consent record per user-client pair
- `scopes` array stores granted permissions
- `expires_at` nullable (None means consent doesn't expire)
- Demonstrates user control over third-party access
- Allows users to revoke consent independently of tokens

**Consent Flow**:
1. User authorizes client for first time → consent record created
2. Subsequent authorizations check existing consent
3. User can revoke consent via settings page
4. Revoking consent should also revoke associated tokens

---

## Database Initialization

### Migration Strategy

**Alembic** for database migrations:

```python
# alembic/versions/001_initial_schema.py
def upgrade():
    # Create tables in dependency order
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(80), nullable=False),
        # ... rest of columns
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_table('oauth2_clients', ...)
    op.create_table('oauth2_authorization_codes', ...)
    op.create_table('oauth2_tokens', ...)
    op.create_table('oauth2_consents', ...)
    
    # Create indexes
    op.create_index('idx_users_username', 'users', ['username'])
    # ... rest of indexes

def downgrade():
    # Drop in reverse order
    op.drop_table('oauth2_consents')
    op.drop_table('oauth2_tokens')
    op.drop_table('oauth2_authorization_codes')
    op.drop_table('oauth2_clients')
    op.drop_table('users')
```

### Seed Data Script

**`scripts/seed_db.py`**:

```python
from models import db, User, OAuth2Client
from app import create_app

app = create_app()

with app.app_context():
    # Create demo user
    alice = User(username='alice', email='alice@example.com')
    alice.set_password('password123')
    db.session.add(alice)
    
    bob = User(username='bob', email='bob@example.com')
    bob.set_password('password123')
    db.session.add(bob)
    
    # Create demo client
    demo_client = OAuth2Client(
        client_id='demo-client',
        client_secret='demo-secret',
        client_name='Demo Web Application',
        grant_types=['authorization_code', 'refresh_token'],
        redirect_uris=['http://localhost:9002/callback'],
        response_types=['code'],
        scope='read:profile write:profile read:email'
    )
    db.session.add(demo_client)
    
    # Create machine-to-machine client
    m2m_client = OAuth2Client(
        client_id='service-client',
        client_secret='service-secret',
        client_name='Backend Service',
        grant_types=['client_credentials'],
        redirect_uris=[],
        response_types=[],
        scope='read:api write:api'
    )
    db.session.add(m2m_client)
    
    db.session.commit()
    print("Database seeded successfully!")
```

---

## Indexes and Performance

### Index Strategy

**Primary Indexes** (already defined):
- All primary keys (automatic B-tree indexes)
- Foreign keys for join optimization
- Unique constraints on tokens, codes, emails

**Lookup Optimization**:
- `oauth2_authorization_codes.code` - fast code validation
- `oauth2_tokens.access_token` - fast token introspection
- `oauth2_tokens.refresh_token` - fast refresh lookups

**Expiration Cleanup**:
- `oauth2_authorization_codes.expires_at` - efficient cleanup query
- `oauth2_tokens.access_token_expires_at` - token cleanup

**Query Patterns**:
```sql
-- Fast token validation (uses index on access_token)
SELECT * FROM oauth2_tokens 
WHERE access_token = $1 AND revoked = false;

-- Cleanup expired codes (uses index on expires_at)
DELETE FROM oauth2_authorization_codes 
WHERE expires_at < NOW();

-- User's active tokens (uses index on user_id)
SELECT * FROM oauth2_tokens 
WHERE user_id = $1 AND revoked = false 
ORDER BY issued_at DESC;
```

### Cleanup Jobs

**Scheduled cleanup** (cron or Celery):

```python
def cleanup_expired_codes():
    """Remove expired authorization codes"""
    expired = OAuth2AuthorizationCode.query.filter(
        OAuth2AuthorizationCode.expires_at < datetime.utcnow()
    ).delete()
    db.session.commit()
    return expired

def cleanup_expired_tokens():
    """Remove expired tokens"""
    expired = OAuth2Token.query.filter(
        OAuth2Token.access_token_expires_at < datetime.utcnow(),
        OAuth2Token.refresh_token_expires_at < datetime.utcnow()
    ).delete()
    db.session.commit()
    return expired
```

---

## Educational Queries

### Useful Learning Queries

**View all active tokens for a user**:
```sql
SELECT 
    t.access_token,
    t.scope,
    t.issued_at,
    t.access_token_expires_at,
    c.client_name
FROM oauth2_tokens t
JOIN oauth2_clients c ON t.client_id = c.client_id
WHERE t.user_id = 1 
  AND t.revoked = false
  AND t.access_token_expires_at > NOW()
ORDER BY t.issued_at DESC;
```

**Audit trail of authorization requests**:
```sql
SELECT 
    u.username,
    c.client_name,
    ac.scope,
    ac.auth_time,
    ac.used,
    ac.expires_at
FROM oauth2_authorization_codes ac
JOIN users u ON ac.user_id = u.id
JOIN oauth2_clients c ON ac.client_id = c.client_id
ORDER BY ac.auth_time DESC
LIMIT 50;
```

**Token usage statistics**:
```sql
SELECT 
    c.client_name,
    COUNT(*) as token_count,
    COUNT(*) FILTER (WHERE t.revoked = true) as revoked_count,
    MAX(t.issued_at) as last_issued
FROM oauth2_tokens t
JOIN oauth2_clients c ON t.client_id = c.client_id
GROUP BY c.client_name
ORDER BY token_count DESC;
```

---

## Security Considerations

### Password Storage
- ✅ Passwords hashed with PBKDF2 via werkzeug
- ✅ Never store plaintext passwords
- ✅ Password verification via constant-time comparison

### Token Storage
- ✅ Access tokens are JWTs (stateless, can't be revoked without tracking)
- ✅ Refresh tokens are random opaque strings (stored securely)
- ✅ All tokens indexed for fast lookup
- ⚠️ Consider encryption at rest for refresh tokens (future enhancement)

### Client Secrets
- ✅ Generated via cryptographically secure random (`secrets` module)
- ✅ Stored as-is (not hashed) for OAuth2 spec compliance
- ⚠️ Consider hashing client secrets (non-standard but more secure)

### Foreign Key Cascades
- ✅ `ON DELETE CASCADE` ensures orphaned data is cleaned up
- ✅ User deletion removes all associated tokens and codes
- ✅ Client deletion removes all associated tokens and codes

---

## Schema Evolution

### Future Enhancements

**Phase 2 - Advanced Features**:
- `oauth2_scopes` table - dynamic scope management
- `oauth2_token_revocation_log` - audit trail
- `oauth2_introspection_cache` - performance optimization

**Phase 3 - OpenID Connect**:
- `oidc_id_tokens` - ID token storage
- `oidc_userinfo` - user claims management
- `oidc_sessions` - session management

**Phase 4 - Multi-Tenancy**:
- `organizations` - tenant isolation
- Update all tables with `organization_id` foreign key

---

## Summary

This data model provides:
- ✅ Complete OAuth2 authorization server storage
- ✅ PKCE support via code challenges
- ✅ Token lifecycle management (issue, refresh, revoke)
- ✅ User consent tracking
- ✅ Educational clarity through clear relationships
- ✅ Production-relevant patterns (indexes, cascades, constraints)

**Next Step**: Define API contracts for authorization server, resource server, and client app.
