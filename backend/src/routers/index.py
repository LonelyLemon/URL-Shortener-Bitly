from fastapi import APIRouter, File, Form, UploadFile, status
from fastapi.responses import Response

router = APIRouter()

@router.get("/hello")
async def hello_word():
    return "hello world!"
