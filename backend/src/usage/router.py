from fastapi import APIRouter, Depends, Query
from sqlalchemy.future import select
from sqlalchemy import func, desc
from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.usage.models import UsageLog, UsageType, UsageFeature
from src.usage.schemas import UsageSummaryResponse, UsageLogListResponse, UsageLogItem, UsageGroupedSummaryResponse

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

@usage_router.get("/summary/by-feature", response_model=UsageGroupedSummaryResponse)
async def get_usage_summary_by_feature(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    usage_type: UsageType | None = Query(None),
    start: str | None = Query(None, description="YYYY-MM-DD"),
    end: str | None = Query(None, description="YYYY-MM-DD"),
):
    
    q = (
        select(
            UsageLog.usage_feature.label("key"),
            func.count().label("requests"),
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost"),
        )
        .where(UsageLog.user_id == current_user.id)
        .group_by(UsageLog.usage_feature)
    )
    if usage_type:
        q = q.where(UsageLog.usage_type == usage_type)
    if start:
        q = q.where(UsageLog.created_at >= func.to_timestamp(func.concat(start, ' 00:00:00'), 'YYYY-MM-DD HH24:MI:SS'))
    if end:
        q = q.where(UsageLog.created_at < func.to_timestamp(func.concat(end, ' 00:00:00'), 'YYYY-MM-DD HH24:MI:SS') + func.make_interval(days=1))

    res = await db.execute(q)
    rows = res.mappings().all()

    items = []
    total_requests = total_tokens = 0
    total_cost = 0.0
    for r in rows:
        items.append({
            "key": r["key"].value if isinstance(r["key"], UsageFeature) else r["key"],
            "requests": int(r["requests"] or 0),
            "prompt_tokens": int(r["prompt_tokens"] or 0),
            "completion_tokens": int(r["completion_tokens"] or 0),
            "total_tokens": int(r["total_tokens"] or 0),
            "cost": float(r["cost"] or 0.0),
        })
        total_requests += int(r["requests"] or 0)
        total_tokens   += int(r["total_tokens"] or 0)
        total_cost     += float(r["cost"] or 0.0)

    return {"items": items, "total_requests": total_requests, "total_tokens": total_tokens, "total_cost": total_cost}


@usage_router.get("/timeseries", response_model=list[dict])
async def get_usage_timeseries(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    usage_feature: UsageFeature = Query(...),
    usage_type: UsageType | None = Query(None),
    interval: str = Query("day", regex="^(day|month)$"),
    start: str | None = Query(None, description="YYYY-MM-DD"),
    end: str | None = Query(None, description="YYYY-MM-DD"),
):
    
    bucket = func.date_trunc("day", UsageLog.created_at) if interval == "day" \
             else func.date_trunc("month", UsageLog.created_at)

    q = (
        select(
            bucket.label("bucket"),
            func.count().label("requests"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost"),
        )
        .where(
            UsageLog.user_id == current_user.id,
            UsageLog.usage_feature == usage_feature
        )
        .group_by(bucket)
        .order_by(bucket)
    )
    if usage_type:
        q = q.where(UsageLog.usage_type == usage_type)
    if start:
        q = q.where(UsageLog.created_at >= func.to_timestamp(func.concat(start, ' 00:00:00'), 'YYYY-MM-DD HH24:MI:SS'))
    if end:
        q = q.where(UsageLog.created_at < func.to_timestamp(func.concat(end, ' 00:00:00'), 'YYYY-MM-DD HH24:MI:SS') + func.make_interval(days=1))

    res = await db.execute(q)
    rows = res.mappings().all()
    return [
        {
            "date": r["bucket"].date().isoformat(),
            "requests": int(r["requests"] or 0),
            "tokens": int(r["total_tokens"] or 0),
            "cost": float(r["cost"] or 0.0),
        }
        for r in rows
    ]
