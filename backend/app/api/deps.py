import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import decode_token
from app.models.user import User
 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login')
 
async def get_current_user(token: str = Depends(oauth2_scheme),
                            db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    user_id = payload.get('sub')
    if not user_id: raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Invalid token payload')
    try:
        uid = uuid.UUID(user_id)
    except (ValueError, TypeError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Invalid token payload')
    user = db.query(User).filter(User.id == uid).first()
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'User not found or inactive')
    return user
 
async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, 'Admin privileges required')
    return current_user
