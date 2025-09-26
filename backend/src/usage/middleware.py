from datetime import datetime, timezone
from typing import Optional, Tuple
from fastapi import Request, HTTPException, BackgroundTasks, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response
import json
from cachetools import TTLCache

from src.core.database import get_async_session
from src.usage.usage_limits import UsageLimitService
from src.usage.log_usage import log_usage
from src.usage.notifications import UsageNotificationService
from src.usage.models import UsageType  # Added import
from src.auth.dependencies import get_current_user_from_token
from src.core.exceptions import UsageLimitExceeded
from src.core.config import settings

class UsageEnforcementMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        # Cache for rate limiting - stores requests per minute per user
        # TTL of 60 seconds (1 minute)
        self.rate_limit_cache = TTLCache(maxsize=10000, ttl=60)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Skip enforcement for excluded paths
        if self._should_skip_enforcement(request.url.path):
            return await call_next(request)

        # Get current user from token
        try:
            token = request.headers.get("Authorization", "").replace("Bearer ", "")
            if not token:
                return await call_next(request)

            async for db in get_async_session():
                current_user = await get_current_user_from_token(token, db)
                if not current_user:
                    return await call_next(request)

                user_id = str(current_user.id)

                # Initialize services
                limit_service = UsageLimitService(db)
                notification_service = UsageNotificationService(db)

                # Check rate limiting
                current_minute = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
                cache_key = f"{user_id}:{current_minute}"
                current_requests = self.rate_limit_cache.get(cache_key, 0)

                if not await limit_service.check_rate_limit(user_id, current_requests + 1):
                    raise HTTPException(
                        status_code=429,
                        detail="Rate limit exceeded. Please try again later."
                    )

                # Update rate limit counter
                self.rate_limit_cache[cache_key] = current_requests + 1

                # Determine usage type and cost
                usage_type, estimated_cost = self._get_usage_details(request)

                # Check usage limits
                try:
                    is_allowed, warning = await limit_service.validate_usage(
                        user_id,
                        usage_type,
                        estimated_cost,
                        raise_exception=True
                    )

                    # Process the request
                    response = await call_next(request)

                    # Log usage with limit checking
                    background_tasks = BackgroundTasks()
                    warning = await log_usage(
                        None,  # ctx not used
                        user_id=user_id,
                        model="api",  # Default for API calls
                        usage={},  # No token usage for regular API calls
                        cost=estimated_cost,
                        usage_type=usage_type,
                        background_tasks=background_tasks,
                        check_limits=False  # Already checked above to avoid double checking
                    )

                    # Handle warnings
                    if warning:
                        response.headers["X-Usage-Warning"] = warning
                        # Process warning notification in background
                        background_tasks = BackgroundTasks()
                        await notification_service.process_warning(
                            user_id,
                            warning,
                            background_tasks
                        )
                    
                    return response

                except UsageLimitExceeded as e:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail=str(e)
                    )
                except HTTPException:
                    raise
                except Exception as e:
                    print(f"Error in usage enforcement: {str(e)}")
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail="Internal server error"
                    )
        except Exception as e:
            print(f"Unexpected error in middleware: {str(e)}")
            return await call_next(request)

    def _should_skip_enforcement(self, path: str) -> bool:
        """Determine if enforcement should be skipped for this path"""
        excluded_paths = [
            "/health",
            "/docs",
            "/openapi.json",
            "/metrics",
            "/subscriptions/plans",  # Allow plan viewing without enforcement
            "/auth/login",
            "/auth/register"
        ]
        return any(path.endswith(excluded) for excluded in excluded_paths)

    def _get_usage_details(self, request: Request) -> Tuple[UsageType, float]:  # Fixed return type
        """Determine usage type and estimated cost based on the request"""
        path = request.url.path
        method = request.method

        # Default values
        usage_type = UsageType.api  # Use enum
        base_cost = 0.01

        # Adjust based on endpoint and method
        if "/chat/" in path:
            if method == "POST":
                base_cost = 0.05  
            usage_type = UsageType.api  # Chat is also API usage
        elif "/api/" in path:
            usage_type = UsageType.api
        else:
            usage_type = UsageType.webapp

        # Adjust cost based on method
        method_multipliers = {
            "GET": 1.0,
            "POST": 1.5,
            "PUT": 1.2,
            "DELETE": 1.0
        }
        
        final_cost = base_cost * method_multipliers.get(method, 1.0)
        
        return usage_type, final_cost