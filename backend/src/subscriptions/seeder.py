from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.subscriptions.models import Plan, PlanType

async def seed_subscription_plans(db: AsyncSession):
    """Create default subscription plans"""
    
    # Check if plans already exist
    result = await db.execute(select(Plan).where(Plan.plan_type == PlanType.FREE))
    if result.scalar_one_or_none():
        print("Subscription plans already exist, skipping seeding...")
        return

    # Define plans
    plans_data = [
        {
            "name": "Free Plan",
            "plan_type": PlanType.FREE,
            "description": "Perfect for getting started with basic AI features",
            "price_monthly": Decimal("0.00"),
            "price_yearly": Decimal("0.00"),
            "api_calls_limit": 1000,
            "webapp_usage_limit": 500,
            "monthly_cost_limit": Decimal("5.00"),
            "api_keys_limit": 1,
            "rate_limit_per_minute": 30,
            "sort_order": 1,
        },
        {
            "name": "Basic Plan",
            "plan_type": PlanType.BASIC,
            "description": "Ideal for individuals and small projects",
            "price_monthly": Decimal("19.99"),
            "price_yearly": Decimal("199.99"),
            "api_calls_limit": 10000,
            "webapp_usage_limit": 5000,
            "monthly_cost_limit": Decimal("50.00"),
            "api_keys_limit": 3,
            "rate_limit_per_minute": 100,
            "sort_order": 2,
        },
        {
            "name": "Pro Plan",
            "plan_type": PlanType.PRO,
            "description": "Perfect for growing businesses and power users",
            "price_monthly": Decimal("49.99"),
            "price_yearly": Decimal("499.99"),
            "api_calls_limit": 50000,
            "webapp_usage_limit": 25000,
            "monthly_cost_limit": Decimal("200.00"),
            "api_keys_limit": 10,
            "rate_limit_per_minute": 300,
            "sort_order": 3,
        },
        {
            "name": "Enterprise Plan",
            "plan_type": PlanType.ENTERPRISE,
            "description": "Tailored for large organizations",
            "price_monthly": Decimal("199.99"),
            "price_yearly": Decimal("1999.99"),
            "api_calls_limit": None,  # Unlimited
            "webapp_usage_limit": None,  # Unlimited
            "monthly_cost_limit": Decimal("1000.00"),
            "api_keys_limit": 50,
            "rate_limit_per_minute": 1000,
            "sort_order": 4,
        }
    ]

    # Create plans
    for plan_data in plans_data:
        plan = Plan(**plan_data)
        db.add(plan)

    await db.commit()
    print("Successfully seeded subscription plans!")