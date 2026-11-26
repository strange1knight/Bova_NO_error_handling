from fastapi import APIRouter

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
