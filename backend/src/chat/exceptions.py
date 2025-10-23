from fastapi import HTTPException, status


class EmptyUserInput(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "User input cannot be empty",
        )


class AttachmentNotFound(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )
        

class AIStreamingError(HTTPException):
    def __init__(self, detail: str) -> None:
        super().__init__(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
        )


class ConversationProcessingError(HTTPException):
    def __init__(self, detail: str) -> None:
        super().__init__(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
        )


