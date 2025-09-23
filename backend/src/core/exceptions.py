from fastapi import HTTPException

####     HTTP CODE 400     #####

class ExistedUserCheck(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Email already existed."
        )

class EmptyQueryException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Search query can't be empty."
        )

class EmailVerificationExpired(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Invalid or expired token"
        )

class LoginCodeExpired(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Code expired or not found"
        )

class InvalidLoginCode(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Invalid login code"
        )

#---------------------------------------------------------------#

####     HTTP CODE 401     #####

class InvalidPassword(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Invalid Password !"
        )

class InvalidPasswordMatch(InvalidPassword):
    detail="Passwords do not match !"

class InvalidToken(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Invalid Token"
        )

class CredentialException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Could not validate credential",
            headers={"WWW-Authenticate": "Bearer"}
        )

#---------------------------------------------------------------#

####     HTTP CODE 403     #####

class EmailNotVerified(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=403,
            detail="Verify your email first"
        )

#---------------------------------------------------------------#

####     HTTP CODE 404     #####

class InvalidUser(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=404,
            detail="Invalid User - User not found."
        )

class InvalidConversation(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=404,
            detail="Conversation not found or not owned by user."
        )

#---------------------------------------------------------------#

class TooManyVerificationResend(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=429,
            detail="Too many request, wait before requesting again"
        )

class UsageLimitExceeded(HTTPException):
    def __init__(self, detail: str):
        super().__init__(
            status_code=429,
            detail=detail
        )

class APIKeyInvalid(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Invalid or inactive API Key"
        )