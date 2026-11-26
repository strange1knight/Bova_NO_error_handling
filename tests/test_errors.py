import json

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.logging_config import setup_logging
from app.main import app

client = TestClient(app, raise_server_exceptions=False)
user = {"username": "alice", "age": 25, "email": "alice@example.com", "password": "Example1!"}


@pytest.mark.parametrize(("path", "status", "kind"), [
    ("/test/a/-5", 409, "CustomAError"), ("/test/b/101", 404, "CustomBError"),
    ("/test/boom", 500, "InternalServerError"), ("/missing", 404, "HTTPException"),
])
def test_error(path, status, kind):
    response = client.get(path)
    assert response.status_code == status
    assert response.json()["error_type"] == kind
    assert response.headers["X-Request-ID"]


def test_registration():
    assert client.post("/users/register", json=user).json() == {"username": "alice", "email": user["email"]}
    response = client.post("/users/register", json=user | {"age": 18, "password": "onlyletters"})
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert {e["field"] for e in response.json()["errors"]} == {"body.age", "body.password"}


def test_log_file(tmp_path):
    old_file = settings.log_file
    path = tmp_path / "test.log"
    settings.log_file = str(path)
    try:
        setup_logging()
        response = client.post("/users/register", json=user | {"age": 16})
        line = path.read_text(encoding="utf-8")
        assert user["password"] not in line
        extra = json.loads(line)["record"]["extra"]
        assert extra["body"]["password"] == "***"
        assert extra["request_id"] == response.headers["X-Request-ID"]
    finally:
        settings.log_file = old_file
        setup_logging()
