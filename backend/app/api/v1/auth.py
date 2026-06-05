import base64, secrets
from urllib.parse import urlencode
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import httpx
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.oauth_account import OAuthAccount
from app.schemas.auth import UserCreate, UserResponse, TokenResponse, RefreshRequest
 
router = APIRouter()
 
def _spotify_basic():
    creds = f'{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}'
    return base64.b64encode(creds.encode()).decode()
 
def _upsert_oauth(db, platform, platform_user_id, access_token, refresh_token,
                  expires_at, scope, email, username, avatar_url):
    account = db.query(OAuthAccount).filter_by(platform=platform,
        platform_user_id=platform_user_id).first()
    if account:
        account.access_token = access_token; account.refresh_token = refresh_token
        account.expires_at = expires_at; db.commit(); return account.user
    user = db.query(User).filter_by(email=email).first()
    if not user:
        user = User(email=email, username=username, full_name=username, avatar_url=avatar_url)
        db.add(user); db.flush()
    account = OAuthAccount(user_id=user.id, platform=platform,
        platform_user_id=platform_user_id, access_token=access_token,
        refresh_token=refresh_token, expires_at=expires_at, scope=scope)
    db.add(account); db.commit(); return user
 
@router.post('/register', response_model=UserResponse, status_code=201)
async def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, 'Email already registered')
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(400, 'Username already taken')
    user = User(email=data.email, username=data.username, full_name=data.full_name,
                hashed_password=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user); return user
 
@router.post('/login', response_model=TokenResponse)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password or ''):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Incorrect credentials')
    return {'access_token': create_access_token({'sub': str(user.id)}),
            'refresh_token': create_refresh_token({'sub': str(user.id)}),
            'token_type': 'bearer'}
 
@router.post('/refresh', response_model=TokenResponse)
async def refresh_token(body: RefreshRequest):
    payload = decode_token(body.refresh_token)
    if payload.get('type') != 'refresh': raise HTTPException(401, 'Invalid refresh token')
    return {'access_token': create_access_token({'sub': payload['sub']}),
            'refresh_token': create_refresh_token({'sub': payload['sub']}),
            'token_type': 'bearer'}
 
@router.get('/me', response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)): return current_user
