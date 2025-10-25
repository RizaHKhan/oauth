from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    authorization_server_url: str = "http://localhost:8000"
    authorization_server_internal_url: str = "http://authorization-server:8000"
    client_app_port: int = 8002
    client_app_url: str = "http://localhost:8002"
    
    oauth2_client_id: str = "web-client"
    oauth2_client_secret: str = "web-secret"
    oauth2_redirect_uri: str = "http://localhost:8002/callback"
    
    session_secret_key: str = "change-this-to-a-random-secret-key-in-production"
    
    log_level: str = "INFO"
    log_format: str = "json"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
