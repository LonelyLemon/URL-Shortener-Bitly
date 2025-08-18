from fastapi import APIRouter

from .index import router

api_router = APIRouter()

api_router.include_router(router, prefix="")
