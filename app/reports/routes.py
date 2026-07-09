from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime
from zoneinfo import ZoneInfo
import csv
import io

from app.auth.security import is_logged_in
from app.db.database import get_report_summary

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

THAI_TZ = ZoneInfo("Asia/Bangkok")

@router.get("/reports", response_class=HTMLResponse)
def reports(request: Request, date: str = Query(None)):
    if not is_logged_in(request):
        return RedirectResponse(url="/login", status_code=302)

    if not date:
        date = datetime.now(THAI_TZ).strftime("%Y-%m-%d")

    summary, hourly, logs = get_report_summary(date)

    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={
            "date": date,
            "summary": summary,
            "hourly": hourly,
            "logs": logs
        }
    )

@router.get("/reports/export")
def export_csv(request: Request, date: str = Query(None)):
    if not is_logged_in(request):
        return RedirectResponse(url="/login", status_code=302)

    if not date:
        date = datetime.now(THAI_TZ).strftime("%Y-%m-%d")

    summary, hourly, logs = get_report_summary(date)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["timestamp", "camera", "in_count", "out_count", "current_people"])

    for row in logs:
        writer.writerow([
            row["timestamp"],
            row["camera"],
            row["in_count"],
            row["out_count"],
            row["current_people"]
        ])

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=people_report_{date}.csv"}
    )
