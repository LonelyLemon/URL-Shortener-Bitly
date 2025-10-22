from fastapi import HTTPException, status


#---------------------------------------------------------------#

####     HTTP CODE 400     #####

class LoginCodeExpired(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Code expired or not found"
        )

class InvalidLoginCode(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid login code"
        )

#---------------------------------------------------------------#

####     HTTP CODE 401     #####

class InvalidPassword(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Password !"
        )

class CredentialException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credential",
            headers={"WWW-Authenticate": "Bearer"}
        )

#---------------------------------------------------------------#

####     HTTP CODE 403     #####

class EmailNotVerified(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verify your email first"
        )

#---------------------------------------------------------------#



