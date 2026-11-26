import json
import sys

from loguru import logger

from app.config import settings

private = {
    "authorization", "cookie", "set-cookie", "x-api-key", "x-auth-token",
    "password", "token", "access_token", "refresh_token", "secret", "old_password", "new_password",
}


def masked(value):
    if isinstance(value, dict):
        return {k: "***" if k.lower() in private else masked(v) for k, v in value.items()}
    if isinstance(value, list):
        return [masked(item) for item in value]
    return value


class CaptureBody:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        preview = bytearray()
        scope.setdefault("state", {})["body_preview"] = preview

        async def read():
            message = await receive()
            chunk = message.get("body", b"")
            preview.extend(chunk[:2049 - len(preview)])
            return message

        await self.app(scope, read, send)


def context(request, status):
    raw = getattr(request.state, "body_preview", b"")
    body = None
    if len(raw) > 2048:
        body = "[body larger than 2048 bytes]"
    elif raw:
        try:
            parsed = json.loads(raw)
            body = masked(parsed) if isinstance(parsed, (dict, list)) else "[scalar]"
        except (ValueError, UnicodeError):
            body = "[invalid JSON]"
    return {
        "request_id": request.state.request_id,
        "method": request.method, "path": request.url.path, "status": status,
        "headers": masked(dict(request.headers)), "query": masked(dict(request.query_params)),
        "params": masked(request.path_params), "cookies": dict.fromkeys(request.cookies, "***"),
        "client": list(request.client) if request.client else None, "body": body,
    }


def log_error(request, exc, status):
    entry = logger.bind(**context(request, status), error_type=type(exc).__name__)
    if status == 500:
        entry.opt(exception=exc).error("Unexpected error")
    else:
        entry.error("Request failed")


def setup_logging():
    logger.remove()
    logger.add(sys.stderr, level=settings.log_level, format="{time:HH:mm:ss} {level} {message} {extra}", diagnose=False)
    logger.add(settings.log_file, rotation=["00:00", "10 MB"], retention="7 days", compression="gz",
               serialize=True, level=settings.log_level, diagnose=False)
