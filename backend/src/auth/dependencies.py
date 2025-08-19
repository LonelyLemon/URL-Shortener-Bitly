from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.core.database import SessionDep
from src.auth.services import decode_token  
from src.users.models import User
from src.core.exceptions import InvalidUser, InvalidToken

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_current_user(db: SessionDep, 
                           token:str = Depends(oauth2_scheme)) -> User:

    payload = decode_token(token)
    if not payload:
        raise InvalidToken()
    email = payload.get("sub")
    if not email:
        raise InvalidToken()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    return user
