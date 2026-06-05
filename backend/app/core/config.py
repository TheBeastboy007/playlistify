from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List

class Settings(BaseSettings):
    APP_NAME: str = 'Universal Playlist Hub'
    VERSION: str = '1.0.0'
    DEBUG: bool = False
    SECRET_KEY: str
    ALGORITHM: str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    DATABASE_URL: str
    REDIS_URL: str = 'redis://localhost:6379/0'

    # OAuth Credentials
    SPOTIFY_CLIENT_ID: str
    SPOTIFY_CLIENT_SECRET: str
    SPOTIFY_REDIRECT_URI: str

    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_REDIRECT_URI: str

    APPLE_TEAM_ID: str
    APPLE_KEY_ID: str
    APPLE_PRIVATE_KEY: str

    DEEZER_APP_ID: str
    DEEZER_SECRET: str

    TIDAL_CLIENT_ID: str
    TIDAL_CLIENT_SECRET: str

    SOUNDCLOUD_CLIENT_ID: str
    SOUNDCLOUD_CLIENT_SECRET: str

    CORS_ORIGINS: List[str] = ['http://localhost:5173']
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = '.env'

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()