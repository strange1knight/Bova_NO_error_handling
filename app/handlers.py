from fastapi import Request
from fastapi.responses import JSONResponse

from app.logging_config import log_error
from app.schemas import ErrorResponse, ProblemDetails


def error_response(status_code, error_type, message, details=None, headers=None):
    body = ErrorResponse(status_code=status_code, error_type=error_type, message=message, details=details)
    return JSONResponse(body.model_dump(), status_code=status_code, headers=headers)


async def custom_error(request: Request, exc):
    log_error(request, exc, exc.status_code)
    return error_response(exc.status_code, exc.error_type, str(exc))


async def internal_error(request: Request, exc: Exception):
    log_error(request, exc, 500)
    return error_response(500, "InternalServerError", "Internal Server Error",
                          headers={"X-Request-ID": request.state.request_id})


async def validation_error(request, exc):
    log_error(request, exc, 422)
    errors = [
        {"field": ".".join(map(str, e["loc"])), "message": e["msg"], "code": e["type"]}
        for e in exc.errors()
    ]
    problem = ProblemDetails(instance=request.url.path, errors=errors)
    return JSONResponse(problem.model_dump(), status_code=422, media_type="application/problem+json")


async def http_error(request, exc):
    log_error(request, exc, exc.status_code)
    return error_response(exc.status_code, "HTTPException", str(exc.detail), headers=exc.headers)
