import fastapi
import src.models
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from arq.connections import create_pool, RedisSettings

from src.core.config import settings
from src.auth.router import auth_route
from src.users.router import user_route
# from src.auth.middleware import AuthMiddleware
from src.chat.routers import chat_router
from src.apikeys.router import apikey_router
from src.usage.router import usage_router
from src.subscriptions.router import subscription_router
from src.subscriptions.plan_changes import plan_changes_router
from src.subscriptions.lifecycle_router import lifecycle_router

# from src.utils.migartion import run_alembic_migrations
from starlette.middleware.cors import CORSMiddleware

THIS_DIR = Path(__file__).parent


@asynccontextmanager
async def lifespan(_app: fastapi.FastAPI):
    
    _app.state.arq_pool = await create_pool(RedisSettings())
    # place pre funciton here
    yield
    await _app.state.arq_pool.close()

app = fastapi.FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGINS_REGEX,
    allow_credentials=True,
    allow_methods=("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"),
    allow_headers=settings.CORS_HEADERS,
)

# app.add_middleware(AuthMiddleware)

# @app.exception_handler(RequestValidationError)
# async def validation_exception_handler(request: Request, exc: RequestValidationError):
#     return JSONResponse(
#         status_code=400,
#         content={"msg": exc.errors()[0]["msg"]},
#     )


app.include_router(auth_route)
app.include_router(user_route)
app.include_router(chat_router)
app.include_router(apikey_router)
app.include_router(usage_router)
app.include_router(subscription_router)
app.include_router(plan_changes_router)
app.include_router(lifecycle_router)