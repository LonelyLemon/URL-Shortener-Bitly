from contextlib import asynccontextmanager
from pathlib import Path

import fastapi
import uvicorn
from fastapi import APIRouter, File, Form, Request, UploadFile, status
from fastapi.responses import Response
from src.core.db import SessionDep

router = APIRouter()
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from src.core.config import settings

# from src.pre_start import seed_data
from src.routers import api_router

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

app.include_router(api_router)

