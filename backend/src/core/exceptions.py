from fastapi import HTTPException, status


class EmptyQueryException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=400,
            detail="Search query can't be empty."
        )


class InvalidToken(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=401,
            detail="Invalid Token"
        )




class InvalidUser(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid User - User not found."
        )



class InvalidConversation(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=404,
            detail="Conversation not found or not owned by user."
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