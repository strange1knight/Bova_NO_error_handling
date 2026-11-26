from fastapi import FastAPI

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.handlers import custom_error
from app.config import settings
from app.routers import users_router, test_routes_router

app = FastAPI(title=settings.app_name)
app.add_exception_handler(CustomExceptionA, custom_error)
app.add_exception_handler(CustomExceptionB, custom_error)
app.include_router(users_router)
app.include_router(test_routes_router)


@app.get("/")
async def root():
    return {"message": "Hello, Error Handling Lab!"}
