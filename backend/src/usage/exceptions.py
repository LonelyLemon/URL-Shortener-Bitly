from fastapi import HTTPException, status


class UsageSubscriptionNotFound(HTTPException):
    """Raised when usage data is requested without an active subscription."""

    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription found",
        )


class UsageSimulationFailed(HTTPException):
    """Raised when a usage simulation cannot be completed."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
        )