from fastapi import APIRouter

from app.schemas import ProblemDetails, UserCreate, ValidationErrorDetail

router = APIRouter(prefix="/users")


example = ProblemDetails(instance="/users/register", errors=[
    ValidationErrorDetail(field="body.age", message="Input should be greater than 18", code="greater_than")
])
problem_schema = ProblemDetails.model_json_schema()
problem_schema["properties"]["errors"]["items"] = problem_schema.pop("$defs")["ValidationErrorDetail"]


@router.post("/register", responses={
    422: {"description": "Validation Error", "content": {
        "application/problem+json": {"schema": problem_schema, "example": example.model_dump()}
    }}
})
async def register(user: UserCreate):
    return {"username": user.username, "email": user.email}
