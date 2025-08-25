from fastapi import APIRouter, Depends, Body, BackgroundTasks
from sqlalchemy.future import select
from arq import create_pool
from arq.connections import RedisSettings

from src.users.schemas import UserCreate, UserResponse, UserUpdate, ForgotPasswordRequest
from src.core.database import SessionDep
from src.core.exceptions import ExistedUserCheck, InvalidUser, InvalidPasswordMatch
from src.core import arq_worker
from src.users.models import User
from src.auth.services import get_password_hash, verify_reset_token, create_reset_token
from src.auth.dependencies import get_current_user
from src.auth.send_mail import send_reset_email

user_route = APIRouter(
    tags=["User"],
    prefix="/users"
)

#       REGISTER ROUTE      #

@user_route.post('/register', response_model=UserResponse)
async def register(user: UserCreate, 
                   db: SessionDep): 
    result = await db.execute(select(User).where(user.email == User.email))
    existed_user = result.scalar_one_or_none()
    if existed_user:
        raise ExistedUserCheck()
    hashed_pw = get_password_hash(user.password)
    new_user = User(
        username = user.username,
        email = user.email,
        hashed_password = hashed_pw
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

#       END REGISTER ROUTE      #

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
                          payload: ForgotPasswordRequest    ):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    reset_token = create_reset_token(user.email)
    redis = await create_pool(RedisSettings(host="127.0.0.1", port=6379))
    await redis.enqueue_job("send_reset_email", user.email, reset_token)
    
    return {"msg": "Reset email sent"}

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
