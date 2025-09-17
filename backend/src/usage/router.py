from fastapi import APIRouter, Depends, Query
from sqlalchemy.future import select
from sqlalchemy import func, desc
from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.usage.models import UsageLog, UsageType
from src.usage.schemas import UsageSummaryResponse, UsageLogListResponse, UsageLogItem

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