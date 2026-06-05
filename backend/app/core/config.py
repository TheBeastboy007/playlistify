from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List
 
class Settings(BaseSettings):
    APP_NAME: str = 'Playlistify'
    VERSION:  str = '1.0.0'
    DEBUG:    bool = False
    FRONTEND_URL: str = 'http://localhost:5173'
    SECRET_KEY: str
    ALGORITHM:  str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS:   int = 30
    DATABASE_URL: str
    REDIS_URL:    str = 'redis://localhost:6379/0'
    CORS_ORIGINS: List[str] = ['http://localhost:5173']
    SPOTIFY_CLIENT_ID: str = ''
    SPOTIFY_CLIENT_SECRET: str = ''
    SPOTIFY_REDIRECT_URI: str = ''
    GOOGLE_CLIENT_ID: str = ''
    GOOGLE_CLIENT_SECRET: str = ''
    GOOGLE_REDIRECT_URI: str = ''
    DEEZER_APP_ID: str = ''
    DEEZER_SECRET: str = ''
    DEEZER_REDIRECT_URI: str = ''
    TIDAL_CLIENT_ID: str = ''
    TIDAL_CLIENT_SECRET: str = ''
    TIDAL_REDIRECT_URI: str = ''
    SOUNDCLOUD_CLIENT_ID: str = ''
    SOUNDCLOUD_CLIENT_SECRET: str = ''
    SOUNDCLOUD_REDIRECT_URI: str = ''
    SENTRY_DSN: str = ''
    class Config:
        env_file = '.env'
        extra    = 'ignore'
 
@lru_cache()
def get_settings() -> Settings: return Settings()
settings = get_settings()