from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ARRAY, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from src.database import Base
import secrets
import hashlib
import base64
from datetime import datetime, timedelta


class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class OAuth2Client(Base):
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
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def generate_client_secret():
        return secrets.token_urlsafe(48)
    
    def check_redirect_uri(self, redirect_uri: str) -> bool:
        return redirect_uri in self.redirect_uris
    
    def check_grant_type(self, grant_type: str) -> bool:
        return grant_type in self.grant_types
    
    def verify_secret(self, client_secret: str) -> bool:
        return self.client_secret == client_secret
    
    def __repr__(self):
        return f'<OAuth2Client {self.client_name}>'


class OAuth2AuthorizationCode(Base):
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
    
    client = relationship('OAuth2Client')
    user = relationship('User')
    
    @staticmethod
    def generate_code():
        return secrets.token_urlsafe(64)
    
    def is_expired(self) -> bool:
        return datetime.utcnow() > self.expires_at
    
    def verify_code_challenge(self, code_verifier: str) -> bool:
        if not self.code_challenge:
            return True
        
        if not code_verifier:
            return False
        
        if self.code_challenge_method == 'S256':
            computed_challenge = base64.urlsafe_b64encode(
                hashlib.sha256(code_verifier.encode('utf-8')).digest()
            ).decode('utf-8').rstrip('=')
            return computed_challenge == self.code_challenge
        elif self.code_challenge_method == 'plain':
            return code_verifier == self.code_challenge
        
        return False
    
    def __repr__(self):
        return f'<AuthorizationCode {self.code[:8]}... for {self.client_id}>'


class OAuth2Token(Base):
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
    
    client = relationship('OAuth2Client')
    user = relationship('User')
    
    def is_access_token_expired(self) -> bool:
        return datetime.utcnow() > self.access_token_expires_at
    
    def is_refresh_token_expired(self) -> bool:
        if not self.refresh_token_expires_at:
            return True
        return datetime.utcnow() > self.refresh_token_expires_at
    
    def is_valid(self) -> bool:
        return not self.revoked and not self.is_access_token_expired()
    
    def revoke(self):
        self.revoked = True
    
    def __repr__(self):
        return f'<OAuth2Token {self.access_token[:16]}... for {self.client_id}>'


class OAuth2Consent(Base):
    __tablename__ = 'oauth2_consents'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    client_id = Column(String(48), ForeignKey('oauth2_clients.client_id', ondelete='CASCADE'), nullable=False, index=True)
    scopes = Column(ARRAY(Text), nullable=False, default=[])
    granted_at = Column(DateTime, default=func.now())
    expires_at = Column(DateTime)
    
    user = relationship('User')
    client = relationship('OAuth2Client')
    
    def is_expired(self) -> bool:
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at
    
    def has_scope(self, scope: str) -> bool:
        return scope in self.scopes
    
    def __repr__(self):
        return f'<Consent user={self.user_id} client={self.client_id}>'
