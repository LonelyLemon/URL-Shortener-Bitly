from fastapi import HTTPException, status


class UsageSimulationFailed(HTTPException):
    """Raised when a usage simulation cannot be completed."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
        )