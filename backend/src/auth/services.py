from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

from src.core.config import settings
from src.core.exceptions import CredentialException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


#Password
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

#JWT Token
def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(seconds=settings.ACCESS_TOKEN_EXPIRES)
    to_encode.update({"exp": expire, "type": "access"})
    jwt_token_encoded = jwt.encode(to_encode, settings.APP_KEY, algorithm=settings.JWT_ALGORITHM)
    return jwt_token_encoded

def create_refresh_token(data:dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRES)
    to_encode.update({"exp": expire, "type": "refresh"})
    jwt_token_encoded = jwt.encode(to_encode, settings.APP_KEY, algorithm=settings.JWT_ALGORITHM)
    return jwt_token_encoded

def decode_token(token:str) -> dict:
    try:
        payload = jwt.decode(token, settings.APP_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return CredentialException()

### Forget Password ###

def create_reset_token(email:str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=5)
    to_encode = {"sub": email, "exp": expire, "type": "reset"}
    return jwt.encode(to_encode, settings.APP_KEY, algorithm=settings.JWT_ALGORITHM)

def verify_reset_token(token:str) -> str:
    try:
        payload = jwt.decode(token, settings.APP_KEY, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("type") != "reset":
            raise CredentialException()
        return payload.get("sub")
    except JWTError:
        raise CredentialException()