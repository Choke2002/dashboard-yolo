from fastapi import FastAPI, WebSocket, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import socket
import json
import os
from dotenv import load_dotenv
import bcrypt

from app.yolo import detect_base64_image
from app.database import init_db

load_dotenv("/home/azureuser/projects/dashboard/.env")

ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS_HASH = os.getenv("ADMIN_PASS_HASH")
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")

app = FastAPI(title="Chok YOLO Dashboard", version="3.0")

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    same_site="lax",
    https_only=False
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

init_db()


def is_logged_in(request: Request):
    return request.session.get("logged_in") == True


@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    if not is_logged_in(request):
        return RedirectResponse(url="/login", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if is_logged_in(request):
        return RedirectResponse(url="/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": None}
    )


@app.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    if username == ADMIN_USER and ADMIN_PASS_HASH and bcrypt.checkpw(
        password.encode("utf-8"),
        ADMIN_PASS_HASH.encode("utf-8")
    ):
        request.session["logged_in"] = True
        request.session["username"] = username
        return RedirectResponse(url="/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Username หรือ Password ไม่ถูกต้อง"}
    )


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)


@app.get("/health")
def health():
    return {
        "status": "ONLINE",
        "hostname": socket.gethostname()
    }


@app.websocket("/ws")
async def websocket_yolo(websocket: WebSocket):
    if websocket.session.get("logged_in") is not True:
        await websocket.close(code=1008)
        return

    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            result = detect_base64_image(data)
            await websocket.send_text(json.dumps(result))

    except Exception as e:
        print("WebSocket closed:", e)
