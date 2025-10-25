from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    authorization_server_url: str = "http://authorization-server:9000"
    resource_server_port: int = 9001
    
    jwt_public_key: str = ""
    jwt_algorithm: str = "RS256"
    
    log_level: str = "INFO"
    log_format: str = "json"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.jwt_public_key = self.jwt_public_key.replace('\\n', '\n')


settings = Settings()
