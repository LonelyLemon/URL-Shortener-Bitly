from fastapi import APIRouter, Depends
from sqlalchemy.future import select

from src.users.schemas import UserCreate, UserResponse, UserUpdate
from src.core.database import SessionDep
from src.core.exceptions import ExistedUserCheck
from src.users.models import User
from src.auth.services import get_password_hash
from src.auth.dependencies import get_current_user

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