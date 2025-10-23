from fastapi import HTTPException, status

from src.auth.exceptions import InvalidPassword

#---------------------------------------------------------------#

####     HTTP CODE 400     #####

class ExistedUserCheck(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already existed."
        )

class EmailVerificationExpired(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token"
        )

#---------------------------------------------------------------#

####     HTTP CODE 401     #####

class InvalidPasswordMatch(InvalidPassword):
    detail="Passwords do not match !"

#---------------------------------------------------------------#

####     HTTP CODE 429     #####

class TooManyVerificationResend(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many request, wait before requesting again"
        )

#---------------------------------------------------------------#

####     HTTP CODE 500     #####

class SubscriptionAssignmentFailed(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to assign free plan",
        )