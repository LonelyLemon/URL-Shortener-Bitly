from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.core.db import SessionDep
from src.service.auth_services import decode_token  
from src.model.models import User
from src.exceptions import InvalidUser, InvalidToken

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

async def get_current_user(token:str = Depends(oauth2_scheme),
                           db: AsyncSession = Depends(SessionDep)) -> User:

    payload = decode_token(token)
    if not payload:
        raise InvalidUser()
    user_id = payload.get("sub")
    if not user_id:
        raise InvalidUser()
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
