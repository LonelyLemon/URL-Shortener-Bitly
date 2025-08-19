from fastapi import APIRouter, Depends, Body, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from src.auth.schemas import UserCreate, UserResponse
from src.core.database import SessionDep
from src.core.exceptions import ExistedUserCheck, InvalidPassword, InvalidUser, CredentialException, InvalidPasswordMatch
from src.auth.models import User
from src.auth.services import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_token, create_reset_token, verify_reset_token
from src.auth.dependencies import get_current_user
from src.auth.send_mail import send_reset_email

#       REGISTER ROUTE      #

register_route = APIRouter(
    tags=["Register"]
)

@register_route.post('/register', response_model=UserResponse)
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

#       LOGIN ROUTE      #

login_route = APIRouter(
    tags=["Login"],
    prefix="/auth"
)

@login_route.post('/login')
async def login(db: SessionDep, 
                login_request: OAuth2PasswordRequestForm = Depends()):
    result = await db.execute(select(User).where(User.email == login_request.username))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    if not verify_password(login_request.password, user.hashed_password):
        raise InvalidPassword()
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

#       END LOGIN ROUTE      #

#---------------------------------------------------------------#

#       REFRESH TOKEN ROUTE      #

refresh_token_route = APIRouter(
    tags=["Refresh-Token"],
    prefix="/auth"
)

@refresh_token_route.post('/refresh')
async def refresh_token(refresh_token: str):
    try:
        payload = decode_token(refresh_token)
        email: str = payload.get("sub")
        token_type: str = payload.get("type")
        if not email or token_type != "refresh":
            raise CredentialException()
    except JWTError:
        raise CredentialException()

    access_token = create_access_token(data={"sub": email})
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
#       END REFRESH TOKEN ROUTE      #

#---------------------------------------------------------------#

#---------------------------------------------------------------#

#       FORGET PASSWORD ROUTE      #

forget_password_route = APIRouter(
    tags=["Forget-Password"],
    prefix="/auth"
)

@forget_password_route.post('/forget-password')
async def forget_password(db: SessionDep, background_tasks: BackgroundTasks ,email: str = Body(...),):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    reset_token = create_reset_token(user.email)
    send_reset_email(background_tasks, user.email, reset_token)
    return {"msg": "Reset email sent"}

@forget_password_route.post('/reset-password') 
async def reset_password(db: SessionDep, 
                         token:str = Body(...), 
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


#       USER ROUTE      #

get_user_route = APIRouter(
    tags=["User"],
    prefix="/auth"
)

@get_user_route.get('/me')
async def get_user(current_user: UserResponse = Depends(get_current_user)):
    return current_user

#       END USER ROUTE