from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from jose import JWTError

from src.auth.services import decode_token
from src.auth.models import User
from src.core.database import SessionLocal
from src.core.exceptions import CredentialException

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        public_paths = ["/register", "/auth/login", "/auth/refresh", "/openapi.json", "/docs", "/redoc", "/auth/forget-password", "/auth/reset-password"]
        if request.url.path in public_paths:
            return await call_next(request)
        
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise CredentialException()
        token = auth_header.split(" ")[1]
        try:
            payload = decode_token(token)
            email: str = payload.get("sub")
            if email is None:
                raise CredentialException()
        except JWTError:
            raise CredentialException()
        
        request.state.user = payload

        response = await call_next(request)
        return response