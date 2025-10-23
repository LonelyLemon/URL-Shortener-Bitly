from fastapi import HTTPException, status


class EmptyQueryException(HTTPException):
    def __init__(self):
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Search query can't be empty."
        )


class InvalidToken(HTTPException):
    def __init__(self):
        super().__init__(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Token"
        )


class APIKeyInvalid(HTTPException):
    def __init__(self):
        super().__init__(
            status_code = status.HTTP_401_UNAUTHORIZED1,
            detail = "Invalid or inactive API Key"
        )


class InvalidUser(HTTPException):
    def __init__(self):
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Invalid User - User not found."
        )


class InvalidConversation(HTTPException):
    def __init__(self):
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Conversation not found or not owned by user."
        )


class UsageLimitExceeded(HTTPException):
    def __init__(self, detail: str):
        super().__init__(
            status_code = status.HTTP_429_TOO_MANY_REQUESTS,
            detail = detail
        )

