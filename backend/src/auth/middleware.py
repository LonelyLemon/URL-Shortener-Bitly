# from typing import Tuple
# from starlette.middleware.base import BaseHTTPMiddleware
# from fastapi import Request
# from jose import JWTError

# from src.auth.services import decode_token
# from src.core.exceptions import CredentialException

# class AuthMiddleware(BaseHTTPMiddleware):
#     def __init__(self, app):
#         super().__init__(app)
#         self.public_paths = {
#             "/users/register",
#             "/auth/login",
#             "/auth/login-verify",
#             "/auth/refresh",
#             "/users/verify-email",
#             "/users/resend-verification",
#             "/users/forget-password",
#             "/users/reset-password",
#             "/chats/",
#             "/chats/createConversation",
#             "/chats/search",
#             "/openapi.json",
            
#         }
#         self.public_prefixes: Tuple[str, ...] = ("/docs", "/redoc")
    
#     async def dispatch(self, request: Request, call_next):
#         if request.method == "OPTIONS":
#             return await call_next(request)
#         path = request.url.path.rstrip("/") or "/"

#         if (path in self.public_paths) or any(path.startswith(p) for p in self.public_prefixes):
#             return await call_next(request)
#         auth_header = request.headers.get("Authorization", "")

#         if not auth_header.startswith("Bearer "):
#             raise CredentialException()

#         token = auth_header.split(" ", 1)[1].strip()
        
#         try:
#             payload = decode_token(token)
#             email: str | None = payload.get("sub")
#             token_type: str | None = payload.get("type")
#             if not email or token_type != "access":
#                 raise CredentialException()
#         except JWTError:
#             raise CredentialException()

#         request.state.user = payload
#         return await call_next(request)