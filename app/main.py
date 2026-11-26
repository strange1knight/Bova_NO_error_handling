from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.handlers import custom_error, internal_error, validation_error, http_error
from app.logging_config import CaptureBody, setup_logging
from app.config import settings
from app.routers import users_router, test_routes_router

setup_logging()
app = FastAPI(title=settings.app_name)
app.add_middleware(CaptureBody)
app.add_exception_handler(HTTPException, http_error)
app.add_exception_handler(RequestValidationError, validation_error)
app.add_exception_handler(Exception, internal_error)
app.add_exception_handler(CustomExceptionA, custom_error)
app.add_exception_handler(CustomExceptionB, custom_error)
app.include_router(users_router)
app.include_router(test_routes_router)


@app.get("/")
async def root():
    return {"message": "Hello, Error Handling Lab!"}


@app.middleware("http")
async def identify_request(request: Request, call_next):
    request.state.request_id = str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response
