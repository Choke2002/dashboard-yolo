from fastapi import APIRouter, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import sqlite3

from app.auth.security import is_logged_in, is_admin, hash_password
from app.db.database import (
    list_users,
    create_user,
    update_user_role,
    update_user_password,
    delete_user,
)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

def require_admin(request: Request):
    return is_logged_in(request) and is_admin(request)

@router.get("/admin/users", response_class=HTMLResponse)
def users_page(request: Request):
    if not is_logged_in(request):
        return RedirectResponse(url="/login", status_code=302)

    if not is_admin(request):
        return HTMLResponse("403 Forbidden", status_code=403)

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={"users": list_users(), "error": None}
    )

@router.post("/admin/users/create")
def create_user_route(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):
    if not require_admin(request):
        return HTMLResponse("403 Forbidden", status_code=403)

    username = username.strip()

    if role not in ["admin", "viewer"]:
        role = "viewer"

    if len(username) < 3 or len(password) < 8:
        return templates.TemplateResponse(
            request=request,
            name="users.html",
            context={"users": list_users(), "error": "Username อย่างน้อย 3 ตัว และ Password อย่างน้อย 8 ตัว"}
        )

    try:
        create_user(username, hash_password(password), role)
    except sqlite3.IntegrityError:
        return templates.TemplateResponse(
            request=request,
            name="users.html",
            context={"users": list_users(), "error": "Username นี้ถูกใช้แล้ว"}
        )

    return RedirectResponse(url="/admin/users", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/admin/users/role")
def change_role(request: Request, user_id: int = Form(...), role: str = Form(...)):
    if not require_admin(request):
        return HTMLResponse("403 Forbidden", status_code=403)

    if role in ["admin", "viewer"]:
        update_user_role(user_id, role)

    return RedirectResponse(url="/admin/users", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/admin/users/password")
def change_password(request: Request, user_id: int = Form(...), password: str = Form(...)):
    if not require_admin(request):
        return HTMLResponse("403 Forbidden", status_code=403)

    if len(password) >= 8:
        update_user_password(user_id, hash_password(password))

    return RedirectResponse(url="/admin/users", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/admin/users/delete")
def delete_user_route(request: Request, user_id: int = Form(...)):
    if not require_admin(request):
        return HTMLResponse("403 Forbidden", status_code=403)

    current_username = request.session.get("username")

    users = list_users()
    target = next((u for u in users if u["id"] == user_id), None)

    if target and target["username"] != current_username:
        delete_user(user_id)

    return RedirectResponse(url="/admin/users", status_code=status.HTTP_303_SEE_OTHER)
