import bcrypt
from fastapi import Request
from app.config import ADMIN_PASS_HASH

def is_logged_in(request: Request) -> bool:
    return request.session.get("logged_in") is True

def verify_password(password: str) -> bool:
    if not ADMIN_PASS_HASH:
        return False

    return bcrypt.checkpw(
        password.encode("utf-8"),
        ADMIN_PASS_HASH.encode("utf-8")
    )
