from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid
 
class UserCreate(BaseModel):
    email: EmailStr; username: str; password: str; full_name: Optional[str] = None
 
class UserResponse(BaseModel):
    id: uuid.UUID; email: str; username: str
    full_name: Optional[str]; avatar_url: Optional[str]; plan: str; is_admin: bool
    class Config: from_attributes = True
 
class TokenResponse(BaseModel):
    access_token: str; refresh_token: str; token_type: str = 'bearer'
 
class RefreshRequest(BaseModel):
    refresh_token: str