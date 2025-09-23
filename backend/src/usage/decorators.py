from functools import wraps
from fastapi import HTTPException, Request, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from src.usage.log_usage import log_usage
from src.usage.models import UsageType  # Added import
from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User

def track_usage(usage_type: UsageType, cost: float = 0.01):  # Changed to UsageType enum
    """
    Decorator for tracking usage in API endpoints
    
    Example:
        @router.post("/some-endpoint")
        @track_usage(UsageType.api, cost=0.05)  # Use enum
        async def some_endpoint(
            request: Request,
            db: SessionDep,
            current_user: User = Depends(get_current_user)
        ):
            # Your endpoint logic here
            return {"message": "Success"}
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get required objects from kwargs
            request = kwargs.get('request')
            db = kwargs.get('db')
            current_user = kwargs.get('current_user')
            
            if not all([request, db, current_user]):
                raise HTTPException(
                    status_code=500,
                    detail="Missing required dependencies for usage tracking"
                )
            
            # Execute the endpoint function first
            response = await func(*args, **kwargs)
            
            # Log the usage with limit checking
            warning = None  # Initialize warning variable
            try:
                background_tasks = BackgroundTasks()
                warning = await log_usage(
                    None,  # ctx not used
                    user_id=str(current_user.id),
                    model="api",  # Default for API calls
                    usage={},  # No token usage for regular API calls
                    cost=cost,
                    usage_type=usage_type,
                    background_tasks=background_tasks,
                    check_limits=True  # Enable limit checking
                )
            except ValueError as e:
                # This is an expected error from usage limits
                raise HTTPException(
                    status_code=429,
                    detail=str(e)
                )
            except Exception as e:
                # Unexpected errors
                print(f"Error logging usage: {str(e)}")
                # Don't fail the request if usage logging fails
                
            # Convert response to JSONResponse if it's a dict
            if isinstance(response, dict):
                response = JSONResponse(content=response)
                
            # Add warning header if present
            if warning:
                response.headers["X-Usage-Warning"] = warning
                
            return response
            
        return wrapper
    return decorator