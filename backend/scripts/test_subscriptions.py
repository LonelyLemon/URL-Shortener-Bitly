import asyncio
import sys
from pathlib import Path

# Add src to path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.core.database import SessionLocal
from src.subscriptions.services import PlanService, SubscriptionService
from src.subscriptions.seeder import seed_subscription_plans
from src.subscriptions.models import PlanType
from src.users.models import User
from sqlalchemy.future import select

async def test_subscription_system():
    """Test all subscription system components"""
    print("🧪 Testing Subscription System")
    print("=" * 50)
    
    async with SessionLocal() as db:
        try:
            # 1. Test seeding plans
            print("\n📦 1. Seeding subscription plans...")
            await seed_subscription_plans(db)
            print("✅ Plans seeded successfully")
            
            # 2. Test plan queries
            plan_service = PlanService(db)
            
            print("\n📋 2. Testing plan queries...")
            plans = await plan_service.get_all_plans()
            print(f"✅ Found {len(plans)} active plans")
            
            print("\n📊 All Available Plans:")
            for plan in plans:
                print(f"  • {plan.name}")
                print(f"    Type: {plan.plan_type.value}")
                print(f"    Monthly: ${plan.price_monthly}")
                print(f"    Yearly: ${plan.price_yearly}")
                print(f"    API Calls: {plan.api_calls_limit or 'Unlimited'}")
                print(f"    API Keys: {plan.api_keys_limit}")
                print(f"    Cost Limit: ${plan.monthly_cost_limit}")
                print()
            
            # 3. Test specific plan queries
            print("🔍 3. Testing specific plan queries...")
            free_plan = await plan_service.get_plan_by_type(PlanType.FREE)
            if free_plan:
                print(f"✅ Free plan found: {free_plan.name}")
                print(f"   Limits: {free_plan.api_calls_limit} API calls, {free_plan.api_keys_limit} API keys")
            else:
                print("❌ Free plan not found!")
            
            pro_plan = await plan_service.get_plan_by_type(PlanType.PRO)
            if pro_plan:
                print(f"✅ Pro plan found: {pro_plan.name} - ${pro_plan.price_monthly}/month")
            else:
                print("❌ Pro plan not found!")
            
            # 4. Test subscription service
            print("\n👤 4. Testing subscription service...")
            subscription_service = SubscriptionService(db)
            
            # Get a test user (if exists)
            result = await db.execute(select(User).limit(1))
            test_user = result.scalar_one_or_none()
            
            if test_user:
                print(f"📧 Using test user: {test_user.email}")
                
                # Check current subscription
                current_sub = await subscription_service.get_user_subscription(test_user.id)
                if current_sub:
                    print(f"✅ User has subscription: {current_sub.plan.name}")
                    print(f"   Status: {current_sub.status.value}")
                    print(f"   Started: {current_sub.started_at}")
                    print(f"   Period End: {current_sub.current_period_end}")
                else:
                    print("🆓 User has no subscription, assigning free plan...")
                    new_sub = await subscription_service.assign_free_plan(test_user.id)
                    if new_sub:
                        print(f"✅ Assigned free plan to user")
                        print(f"   Plan: {new_sub.plan.name}")
                        print(f"   Status: {new_sub.status.value}")
                    else:
                        print("❌ Failed to assign free plan")
            else:
                print("⚠️  No users found in database. Create a user first to test subscriptions.")
            
            # 5. Test plan features
            print("\n🎯 5. Testing plan feature differences...")
            plan_comparison = []
            for plan in plans:
                plan_comparison.append({
                    'name': plan.name,
                    'price': plan.price_monthly,
                    'api_calls': plan.api_calls_limit or 'Unlimited',
                    'api_keys': plan.api_keys_limit,
                    'rate_limit': plan.rate_limit_per_minute
                })
            
            print("\n📊 Plan Comparison Table:")
            print(f"{'Plan':<15} {'Price':<10} {'API Calls':<12} {'Keys':<6} {'Rate/min':<10}")
            print("-" * 60)
            for plan in plan_comparison:
                print(f"{plan['name']:<15} ${plan['price']:<9} {str(plan['api_calls']):<12} {plan['api_keys']:<6} {plan['rate_limit']:<10}")
            
        except Exception as e:
            print(f"❌ Error during testing: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n🎉 Subscription system test completed!")
        print("=" * 50)

async def test_api_simulation():
    """Simulate API endpoint behavior"""
    print("\n🌐 Simulating API endpoint behavior...")
    
    async with SessionLocal() as db:
        plan_service = PlanService(db)
        
        # Simulate GET /subscriptions/plans
        plans = await plan_service.get_all_plans()
        print(f"📋 GET /subscriptions/plans would return {len(plans)} plans")
        
        # Simulate GET /subscriptions/plans/type/free
        free_plan = await plan_service.get_plan_by_type(PlanType.FREE)
        if free_plan:
            print(f"🆓 GET /subscriptions/plans/type/free would return: {free_plan.name}")
        
        # Check if all plan types exist
        plan_types = [PlanType.FREE, PlanType.BASIC, PlanType.PRO, PlanType.ENTERPRISE]
        missing_plans = []
        
        for plan_type in plan_types:
            plan = await plan_service.get_plan_by_type(plan_type)
            if not plan:
                missing_plans.append(plan_type.value)
        
        if missing_plans:
            print(f"⚠️  Missing plan types: {', '.join(missing_plans)}")
        else:
            print("✅ All plan types are available")

async def main():
    """Main test runner"""
    try:
        await test_subscription_system()
        await test_api_simulation()
    except Exception as e:
        print(f"💥 Test failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 Starting Subscription System Tests...")
    asyncio.run(main())