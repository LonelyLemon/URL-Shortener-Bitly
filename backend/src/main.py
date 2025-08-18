import fastapi

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.core.config import settings

# from src.pre_start import seed_data
from src.routers import user

# from src.utils.migartion import run_alembic_migrations
from starlette.middleware.cors import CORSMiddleware

THIS_DIR = Path(__file__).parent


@asynccontextmanager
async def lifespan(_app: fastapi.FastAPI):
    
    # place pre funciton here
    yield

app = fastapi.FastAPI(lifespan=lifespan)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"msg": exc.errors()[0]["msg"]},
    )
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGINS_REGEX,
    allow_credentials=True,
    allow_methods=("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"),
    allow_headers=settings.CORS_HEADERS,
)

app.include_router(user.register_route)
app.include_router(user.login_route)
app.include_router(user.get_user_route)
app.include_router(user.refresh_token_route)
