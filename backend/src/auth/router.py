from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.future import select
from jose import JWTError

from src.core.database import SessionDep
from src.core.exceptions import InvalidPassword, InvalidUser, CredentialException
from src.users.models import User
from src.auth.services import verify_password, create_access_token, create_refresh_token, decode_token


auth_route = APIRouter(
    tags=["Authentication"],
    prefix="/auth"
)

#       LOGIN ROUTE      #

@auth_route.post('/login')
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

@auth_route.post('/refresh')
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

<<<<<<<<< Temporary merge branch 1
#---------------------------------------------------------------#
=========
#---------------------------------------------------------------#




>>>>>>>>> Temporary merge branch 2
