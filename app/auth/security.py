import bcrypt
from fastapi import Request

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    if not password_hash:
        return False
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

def is_logged_in(request: Request) -> bool:
    return request.session.get("logged_in") is True

def is_admin(request: Request) -> bool:
    return request.session.get("role") == "admin"
