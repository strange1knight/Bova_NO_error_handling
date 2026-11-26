from pydantic import BaseModel


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    details: list[dict] | None = None
