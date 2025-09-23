import sys
import os
from datetime import datetime, timezone
from sqlalchemy import select, func

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

from src.usage.models import UsageLog, UsageType
from src.core.database import SessionLocal

async def check_usage_logs():
    async with SessionLocal() as db:
        # Get all usage logs
        query = select(
            UsageLog.user_id,
            UsageLog.usage_type,
            UsageLog.created_at,
            UsageLog.cost,
            UsageLog.prompt_tokens,
            UsageLog.completion_tokens,
            UsageLog.total_tokens
        ).order_by(UsageLog.created_at.desc())
        
        result = await db.execute(query)
        logs = result.all()
        
        print("=== Recent Usage Logs ===")
        for log in logs:
            print(f"""
User ID: {log.user_id}
Usage Type: {log.usage_type}
Created At: {log.created_at}
Cost: {log.cost}
Tokens: {log.prompt_tokens}/{log.completion_tokens}/{log.total_tokens}
-------------------""")
            
        # Get monthly stats
        now = datetime.now(timezone.utc)
        start_of_month = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        
        monthly_stats = select(
            UsageLog.usage_type,
            func.count(UsageLog.id).label("total_calls"),
            func.sum(UsageLog.cost).label("total_cost"),
            func.sum(UsageLog.total_tokens).label("total_tokens")
        ).where(
            UsageLog.created_at >= start_of_month
        ).group_by(UsageLog.usage_type)
        
        result = await db.execute(monthly_stats)
        stats = result.all()
        
        print("\n=== Monthly Stats ===")
        for stat in stats:
            print(f"""
Usage Type: {stat.usage_type}
Total Calls: {stat.total_calls}
Total Cost: {stat.total_cost}
Total Tokens: {stat.total_tokens}
-------------------""")

if __name__ == "__main__":
    import asyncio
    asyncio.run(check_usage_logs())