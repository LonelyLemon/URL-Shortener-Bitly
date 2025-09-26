import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import SessionDep
from src.auth.dependencies import get_current_user
from src.users.models import User
from src.subscriptions.services import PlanService, SubscriptionService
from src.subscriptions.schemas import PlanResponse, UserSubscriptionResponse
from src.subscriptions.models import PlanType

subscription_router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])

# ===================== PUBLIC PLANS ENDPOINTS ======================

@subscription_router.get("/plans", response_model=List[PlanResponse])
async def get_all_plans(db: SessionDep):
    """Get all available subscription plans"""
    plan_service = PlanService(db)
    plans = await plan_service.get_all_plans(include_inactive=False)
    
    result = []
    for plan in plans:
        plan_response = PlanResponse.model_validate(plan)
        result.append(plan_response)
    
    return result

@subscription_router.get("/plans/{plan_id}", response_model=PlanResponse)
async def get_plan_by_id(plan_id: uuid.UUID, db: SessionDep):
    """Get specific plan details"""
    plan_service = PlanService(db)
    plan = await plan_service.get_plan_by_id(plan_id)
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found"
        )
    
    return PlanResponse.model_validate(plan)

@subscription_router.get("/plans/type/{plan_type}", response_model=PlanResponse)
async def get_plan_by_type(plan_type: PlanType, db: SessionDep):
    """Get plan by type (free, basic, pro, enterprise)"""
    plan_service = PlanService(db)
    plan = await plan_service.get_plan_by_type(plan_type)
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan type '{plan_type.value}' not found"
        )
    
    return PlanResponse.model_validate(plan)

# ===================== USER SUBSCRIPTION ENDPOINTS ======================

@subscription_router.get("/my-subscription", response_model=Optional[UserSubscriptionResponse])
async def get_my_subscription(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Get current user's subscription"""
    subscription_service = SubscriptionService(db)
    subscription = await subscription_service.get_user_subscription(current_user.id)
    
    if not subscription:
        # If user doesn't have subscription, assign free plan
        subscription = await subscription_service.assign_free_plan(current_user.id)
        
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to assign free plan"
            )
    
    return UserSubscriptionResponse.model_validate(subscription)

# ===================== UTILITY ENDPOINTS ======================

@subscription_router.post("/assign-free-plan", response_model=UserSubscriptionResponse)
async def assign_free_plan_to_user(
    db: SessionDep,
    current_user: User = Depends(get_current_user)
):
    """Manually assign free plan to user (useful for testing)"""
    subscription_service = SubscriptionService(db)
    
    # Check if user already has subscription
    existing_subscription = await subscription_service.get_user_subscription(current_user.id)
    if existing_subscription:
        return UserSubscriptionResponse.model_validate(existing_subscription)
    
    # Assign free plan
    subscription = await subscription_service.assign_free_plan(current_user.id)
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not assign free plan"
        )
    
    return UserSubscriptionResponse.model_validate(subscription)

# ===================== ADMIN ENDPOINTS (Basic) ======================

@subscription_router.get("/admin/plans", response_model=List[PlanResponse])
async def admin_get_all_plans(
    db: SessionDep,
    current_user: User = Depends(get_current_user),
    include_inactive: bool = True
):
    """Get all plans including inactive ones (Admin endpoint)"""
    # TODO: Add admin role check when user roles are implemented
    # if not current_user.is_admin:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    plan_service = PlanService(db)
    plans = await plan_service.get_all_plans(include_inactive=include_inactive)
    
    result = []
    for plan in plans:
        plan_response = PlanResponse.model_validate(plan)
        result.append(plan_response)
    
    return result

# ===================== HEALTH CHECK ENDPOINT ======================

@subscription_router.get("/health")
async def subscription_health_check(db: SessionDep):
    """Health check endpoint for subscription service"""
    plan_service = PlanService(db)
    plans = await plan_service.get_all_plans()
    
    return {
        "status": "healthy",
        "plans_count": len(plans),
        "timestamp": "2024-01-01T00:00:00Z"
    }