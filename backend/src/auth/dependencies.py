from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from backend.src.database import SessionDep
from backend.src.auth.services import decode_token  
from backend.src.auth.models import User
from backend.src.exceptions import InvalidUser, InvalidToken

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

async def get_current_user(token:str = Depends(oauth2_scheme),
                           db: AsyncSession = Depends(SessionDep)) -> User:

    payload = decode_token(token)
    if not payload:
        raise InvalidToken()
    user_id = payload.get("sub")
    if not user_id:
        raise InvalidToken()
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise InvalidUser()
    return user
