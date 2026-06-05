from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import sentry_sdk
from app.core.config import settings
from app.api.v1 import auth, playlists, conversions, analytics, admin, exports
 
if settings.SENTRY_DSN: sentry_sdk.init(dsn=settings.SENTRY_DSN, traces_sample_rate=0.2)
 
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title=settings.APP_NAME, version=settings.VERSION,
              docs_url='/api/docs', redoc_url='/api/redoc')
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)
 
app.include_router(auth.router,        prefix='/api/v1/auth',        tags=['auth'])
app.include_router(playlists.router,   prefix='/api/v1/playlists',   tags=['playlists'])
app.include_router(conversions.router, prefix='/api/v1/conversions', tags=['conversions'])
app.include_router(analytics.router,   prefix='/api/v1/analytics',   tags=['analytics'])
app.include_router(admin.router,       prefix='/api/v1/admin',       tags=['admin'])
app.include_router(exports.router,     prefix='/api/v1/exports',     tags=['exports'])
 
@app.get('/healthz')
async def health(): return {'status': 'ok', 'version': settings.VERSION}