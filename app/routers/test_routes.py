from fastapi import APIRouter, Request
from loguru import logger

from app.logging_config import context

from app.exceptions import CustomExceptionA, CustomExceptionB

router = APIRouter(prefix="/test")


@router.get("/a/{value}")
async def check_value(value: int):
    if value < 0:
        raise CustomExceptionA("Value cannot be negative")
    return {"message": f"OK, value={value}"}


@router.get("/b/{item_id}")
async def find_item(item_id: int):
    if item_id > 100:
        raise CustomExceptionB(f"Item {item_id} not found")
    return {"message": f"Item {item_id} exists"}


@router.get("/boom")
async def boom():
    raise RuntimeError("Unexpected internal error")


@router.post("/echo")
async def echo(data: dict, request: Request):
    logger.bind(**context(request, 200)).info("Echo")
    return data
