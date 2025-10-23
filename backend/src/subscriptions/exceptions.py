from fastapi import HTTPException, status



class SubscriptionRenewalNotAllowed(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Subscription cannot be renewed in current status",
        )


class PlanNotFound(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Plan not found",
        )


class PlanTypeNotFound(HTTPException):
    def __init__(self, plan_type: str) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = f"Plan type '{plan_type}' not found",
        )


class ActiveSubscriptionNotFound(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "No active subscription found",
        )


class SubscriptionNotFound(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "No subscription found",
        )


class SubscriptionReactivationNotAllowed(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "No cancelled subscription found that can be reactivated",
        )


class SubscriptionProvisioningFailed(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = "Failed to assign free plan",
        )
