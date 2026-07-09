import socket
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import SECRET_KEY
from app.db.database import init_db
from app.auth.routes import router as auth_router
from app.auth.admin_routes import router as admin_router
from app.dashboard.routes import router as dashboard_router
from app.dashboard.websocket import router as websocket_router
from app.reports.routes import router as reports_router

app = FastAPI(
    title="Chok People Counting Dashboard",
    version="4.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    same_site="lax",
    https_only=True,
    max_age=60 * 60 * 8
)

app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(dashboard_router)
app.include_router(websocket_router)
app.include_router(reports_router)

@app.get("/health")
def health():
    return {
        "status": "ONLINE",
        "hostname": socket.gethostname()
    }
