from fastapi import Request
from fastapi.responses import JSONResponse

from app.schemas import ErrorResponse


def error_response(status_code, error_type, message, details=None, headers=None):
    body = ErrorResponse(status_code=status_code, error_type=error_type, message=message, details=details)
    return JSONResponse(body.model_dump(), status_code=status_code, headers=headers)


async def custom_error(request: Request, exc):
    return error_response(exc.status_code, exc.error_type, str(exc))
