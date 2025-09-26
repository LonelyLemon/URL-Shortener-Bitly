from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query, HTTPException, status, Request
from sqlalchemy.future import select
from sqlalchemy import func, desc
from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.usage.models import UsageLog, UsageType
from src.usage.decorators import track_usage
from src.usage.schemas import (
    UsageSummaryResponse,
    UsageLogListResponse,
    UsageLogItem,
    UsageStatsResponse,
    UsageTestResponse,
    UsageSummaryWithLimitsResponse
)

usage_router = APIRouter(prefix="/usage", tags=["Usage"])

@usage_router.get("/summary", response_model=UsageSummaryResponse)
async def get_usage_summary(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    usage_type: UsageType = Query(None)
):
    query = select(
        func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
        func.sum(UsageLog.completion_tokens).label("completion_tokens"),
        func.sum(UsageLog.total_tokens).label("total_tokens"),
        func.sum(UsageLog.cost).label("cost")
    ).where(UsageLog.user_id == current_user.id)
    if usage_type:
        query = query.where(UsageLog.usage_type == usage_type)
    result = await db.execute(query)
    row = result.mappings().first()
    return UsageSummaryResponse(
        prompt_tokens=row["prompt_tokens"] or 0,
        completion_tokens=row["completion_tokens"] or 0,
        total_tokens=row["total_tokens"] or 0,
        cost=row["cost"] or 0.0,
    )

@usage_router.get("/history", response_model=UsageLogListResponse)
async def get_usage_history(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    usage_type: UsageType = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    query = select(UsageLog).where(UsageLog.user_id == current_user.id)
    if usage_type:
        query = query.where(UsageLog.usage_type == usage_type)
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar_one()
    result = await db.execute(
        query.order_by(desc(UsageLog.created_at)).limit(limit).offset(offset)
    )
    logs = result.scalars().all()
    return UsageLogListResponse(
        items=[UsageLogItem.model_validate(log) for log in logs],
        total=total
    )

@usage_router.get("/stats", response_model=UsageSummaryWithLimitsResponse)
async def get_usage_stats(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    usage_type: UsageType = Query(None)
):
    """Get current usage statistics with plan limits"""
    from src.subscriptions.services import SubscriptionService
    
    # Get current usage stats using existing summary endpoint logic
    summary = await get_usage_summary(db, current_user, usage_type)
    
    # Get user's plan limits
    subscription = await SubscriptionService(db).get_user_subscription(current_user.id)
    if not subscription or not subscription.plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription found"
        )
    
    plan = subscription.plan
    
    # Calculate remaining usage
    # Get total number of calls for current month by usage type
    now = datetime.now(timezone.utc)
    start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    
    call_counts_query = select(
        UsageLog.usage_type,
        func.count(UsageLog.id).label("total_calls")
    ).where(
        UsageLog.user_id == current_user.id,
        UsageLog.created_at >= start_of_month
    ).group_by(UsageLog.usage_type)
    
    result = await db.execute(call_counts_query)
    call_counts = {row.usage_type: row.total_calls for row in result}
    
    # Calculate remaining usage based on plan limits
    return UsageSummaryWithLimitsResponse(
        usage=summary,
        api_calls_limit=plan.api_calls_limit,
        api_calls_remaining=None if not plan.api_calls_limit 
            else max(0, plan.api_calls_limit - call_counts.get(UsageType.api, 0)),
        webapp_usage_limit=plan.webapp_usage_limit,
        webapp_usage_remaining=None if not plan.webapp_usage_limit
            else max(0, plan.webapp_usage_limit - call_counts.get(UsageType.webapp, 0)),
        monthly_cost_limit=float(plan.monthly_cost_limit) if plan.monthly_cost_limit else None,
        monthly_cost_remaining=None if not plan.monthly_cost_limit 
            else max(0, float(plan.monthly_cost_limit) - float(summary.cost))
    )

@usage_router.post("/test/{usage_type}", response_model=UsageTestResponse)
@track_usage("test_usage", cost=0.01)
async def test_usage(
    request: Request,
    usage_type: UsageType,  # Use enum directly for type validation
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    num_requests: int = Query(1, ge=1, le=100)
):
    """Test endpoint to simulate different types of usage"""
    from src.usage.log_usage import log_usage
    from fastapi import BackgroundTasks
    
    warnings = []
    total_cost = 0.0
    background_tasks = BackgroundTasks()  # Create background tasks
    
    try:
        for i in range(num_requests):
            # Simulate usage with different costs based on type
            cost = {
                UsageType.api: 0.01,
                UsageType.webapp: 0.005
            }.get(usage_type, 0.01)  # Default to 0.01 if not specified
            
            warning = await log_usage(
                None,  # ctx not used
                user_id=str(current_user.id),
                model="test",
                usage={},  # No token usage for test
                cost=cost,
                usage_type=usage_type,  # Already an enum
                background_tasks=background_tasks,  # Pass background tasks
            )
            
            if warning:
                warnings.append(warning)
            total_cost += cost
            
        return UsageTestResponse(
            success=True,
            message=f"Successfully simulated {num_requests} {usage_type} requests",
            warnings=warnings,
            cost_incurred=total_cost
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e)
        )

@usage_router.get("/warnings")
async def get_usage_warnings(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Get recent usage warnings for the user"""
    from src.usage.notifications import UsageNotificationService
    
    notification_service = UsageNotificationService(db)
    redis = await notification_service._get_redis()
    
    # Get all warning keys for this user
    pattern = f"usage_warning:{current_user.id}:*"
    keys = await redis.keys(pattern)
    
    warnings = []
    for key in keys:
        warning_type = key.decode().split(":")[-1]
        ttl = await redis.ttl(key)
        message = await redis.get(key)
        warnings.append({
            "type": warning_type,
            "message": message.decode() if message else None,
            "expires_in_seconds": ttl
        })
    
    return {
        "warnings": warnings,
        "total_active_warnings": len(warnings)
    }