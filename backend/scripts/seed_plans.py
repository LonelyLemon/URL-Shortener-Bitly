import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.subscriptions.seeder import seed_subscription_plans

async def main():
    async for session in get_session():
        await seed_subscription_plans(session)

if __name__ == "__main__":
    asyncio.run(main())