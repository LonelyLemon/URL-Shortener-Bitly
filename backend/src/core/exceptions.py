from fastapi import HTTPException

class ExistedUserCheck(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Email already existed."
        )

class InvalidUser(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=404,
            detail="Invalid User - User not found !"
        )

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

class EmailVerificationExpired(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Invalid or expired token"
        )

class EmailNotVerified(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=403,
            detail="Verify your email first"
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

class TooManyVerificationResend(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=429,
            detail="Too many request, wait before requesting again"
        )