import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr
from backend.src.model.user import MembershipPlan

# class UserBase(BaseModel):
#     username: str
#     email: EmailStr
#     # membership_plan: MembershipPlan = MembershipPlan.BASIC

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None

class UserResponse(BaseModel):
    id: uuid.UUID
    username: str
    email: EmailStr
    
    class Config:
        from_attributes = True

class CreateToken (BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshToken (BaseModel):
    refresh_token: str