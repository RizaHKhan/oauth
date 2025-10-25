import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://oauth_user:oauth_password@db:5432/oauth_db"
    
    authorization_server_port: int = 9000
    
    session_secret_key: str = "change-this-to-a-random-secret-key-in-production"
    
    jwt_private_key: str = ""
    jwt_public_key: str = ""
    jwt_algorithm: str = "RS256"
    jwt_access_token_expires_minutes: int = 60
    jwt_refresh_token_expires_days: int = 30
    
    log_level: str = "INFO"
    log_format: str = "json"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.jwt_private_key = self.jwt_private_key.replace('\\n', '\n')
        self.jwt_public_key = self.jwt_public_key.replace('\\n', '\n')


settings = Settings()

