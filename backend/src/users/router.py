import uuid

from fastapi import APIRouter, Depends, Body, BackgroundTasks, HTTPException, status
from sqlalchemy.future import select
from arq import create_pool
from arq.connections import RedisSettings
from datetime import datetime, timezone

from src.users.schemas import (
    UserCreate, 
    UserResponse, 
    UserUpdate, 
    ForgotPasswordRequest
    )
from src.core.database import SessionDep
from src.core.config import settings
from src.core.exceptions import InvalidUser

from src.users.exceptions import (
    ExistedUserCheck,
    InvalidPasswordMatch, 
    EmailVerificationExpired, 
    TooManyVerificationResend
    )
from src.users.models import User

from src.auth.services import get_password_hash, verify_reset_token, create_reset_token
from src.auth.dependencies import get_current_user
from src.auth.send_mail import mail_settings

from src.subscriptions.services import SubscriptionService

user_route = APIRouter(
    tags=["User"],
    prefix="/users"
)

#       REGISTER ROUTE      #

@user_route.post('/register', response_model=UserResponse)
async def register(user: UserCreate, 
                   db: SessionDep):
    
    email_norm = user.email.strip().lower()
    result = await db.execute(select(User).where(User.email == email_norm))
    existed_user = result.scalar_one_or_none()

    if existed_user:
        if getattr(existed_user, "is_email_verified", False):
            raise ExistedUserCheck()
        redis = await create_pool(RedisSettings(host = settings.REDIS_HOST, 
                                                port = settings.REDIS_PORT))
        throttle_key = f"verify_resend_throttle:{existed_user.id}"
        if not await redis.get(throttle_key):
            await redis.setex(throttle_key, 60, "1")
            token = str(uuid.uuid4())
            await redis.setex(f"verify:{token}", 24 * 3600, str(existed_user.id))
            if hasattr(existed_user, "email_verification_sent_at"):
                existed_user.email_verification_sent_at = datetime.now(timezone.utc)
                db.add(existed_user)
                await db.commit()
            verification_link = f"{mail_settings.FRONTEND_URL}/verify-email?token={token}"
            await redis.enqueue_job("send_verification_email", existed_user.email, verification_link)

    hashed_pw = get_password_hash(user.password)

    new_user = User(
        username = user.username,
        email = email_norm,
        hashed_password = hashed_pw,
        is_email_verified=False,
        email_verification_sent_at=datetime.now(timezone.utc)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Auto-Assign free plan to new user
    subscription_service = SubscriptionService(db)
    try:
        await subscription_service.assign_free_plan(new_user.id)
        print(f"Assigned free plan to user {new_user.id}")
    except Exception as e:
        print(f"Error: Failed to assign free plan to user {new_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign free plan: {str(e)}"
        )

    redis = await create_pool(RedisSettings(host = settings.REDIS_HOST, port = settings.REDIS_PORT))
    token = str(uuid.uuid4())
    await redis.setex(f"verify:{token}", 24 * 3600, str(new_user.id))

    verification_link = f"{mail_settings.FRONTEND_URL}/verify-email?token={token}"
    await redis.enqueue_job("send_verification_email", new_user.email, verification_link)

    return new_user

#       END REGISTER ROUTE      #

#---------------------------------------------------------------#

#       VERIFY USER ROUTE      #

@user_route.get('/verify-email')
async def verify_email(db: SessionDep, token: str):
    redis = await create_pool(RedisSettings(host = settings.REDIS_HOST, port = settings.REDIS_PORT))

    user_id = await redis.get(f"verify:{token}")
    if not user_id:
        raise EmailVerificationExpired()
    
    user_id_str = user_id.decode()
    try:
        user_uuid = uuid.UUID(user_id_str)
    except ValueError:
        raise EmailVerificationExpired()
    
    await redis.delete(f"verify:{token}")

    result = await db.execute(select(User).where(User.id == user_uuid))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    
    if not user.is_email_verified:
        user.is_email_verified = True
        db.add(user)
        await db.commit()
        await db.refresh(user)

    return {"message": "Email verified successfully"}

@user_route.post('/resend-verification')
async def resend_verification(db: SessionDep, 
                              email: str = Body(..., embed=True)):
    email_norm = email.strip().lower()
    result = await db.execute(select(User).where(User.email == email_norm))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    if getattr(user, "is_email_verified", False):
        return {"message": "Email already verified"}

    redis = await create_pool(RedisSettings(host = settings.REDIS_HOST, port = settings.REDIS_PORT))

    throttle_key = f"verify_resend_throttle:{user.id}"
    if await redis.get(throttle_key):
        raise TooManyVerificationResend()
    await redis.setex(throttle_key, 60, "1")

    token = str(uuid.uuid4())
    await redis.setex(f"verify:{token}", 24 * 3600, str(user.id))

    if hasattr(user, "email_verification_sent_at"):
        user.email_verification_sent_at = datetime.now(timezone.utc)
        db.add(user)
        await db.commit()

    verification_link = f"{mail_settings.FRONTEND_URL}/verify-email?token={token}"
    await redis.enqueue_job("send_verification_email", user.email, verification_link)

    return {"message": "Verification email resent"}

#       END VERIFY USER ROUTE      #

#---------------------------------------------------------------#

#       USER ROUTE      #

@user_route.get('/me')
async def get_user(current_user: UserResponse = Depends(get_current_user)):
    return current_user


@user_route.put('/update-user')
async def update_user(db: SessionDep,
                      update_request: UserUpdate, 
                      current_user: UserResponse = Depends(get_current_user)):
    result = await db.execute(select(User).where(User.id == current_user.id))
    curr_user = result.scalar_one_or_none()
    update_data = update_request.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    for key, value in update_data.items():
        setattr(curr_user, key, value)
    await db.commit()
    await db.refresh(curr_user)
    return curr_user

#       END USER ROUTE

#---------------------------------------------------------------#

#       FORGET PASSWORD ROUTE      #

@user_route.post('/forget-password')
async def forget_password(db: SessionDep,
                          payload: ForgotPasswordRequest):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    reset_token = create_reset_token(user.email)
    redis = await create_pool(RedisSettings(host = settings.REDIS_HOST, port = settings.REDIS_PORT))
    await redis.enqueue_job("send_reset_email", user.email, reset_token)
    
    return {"message": "Reset email sent"}

@user_route.post('/reset-password') 
async def reset_password(db: SessionDep, 
                         token: str = Body(...), 
                         new_password: str = Body(...),
                         confirm_password: str = Body(...)):
    if new_password != confirm_password:
        raise InvalidPasswordMatch()

    email = verify_reset_token(token)

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    
    user.hashed_password = get_password_hash(new_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)

#       END FORGET PASSWORD ROUTE      #

#---------------------------------------------------------------#
