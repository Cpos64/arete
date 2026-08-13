from __future__ import annotations

import copy
import json
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import db
from app.config import load_config
from app.prompts import SESSION_META

BASE_DIR = Path(__file__).resolve().parents[1]

app = FastAPI(title="Arete")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.on_event("startup")
def _startup() -> None:
    db.init_db()


def _today() -> date:
    return date.today()


def _session_meta_for_request(session: str, entry_date: str) -> dict:
    """Return a per-request copy of SESSION_META[session] with dynamic
    options (virtue catalog / that day's virtue focus) filled in."""
    meta = copy.deepcopy(SESSION_META[session])

    if session == "morning":
        for prompt in meta["prompts"]:
            if prompt["key"] == "virtue_focus":
                prompt["options"] = db.list_active_virtue_names()

    if session == "evening":
        morning_entry = db.get_entry(entry_date, "morning")
        focus = (morning_entry or {}).get("virtue_focus") or db.list_active_virtue_names()
        for prompt in meta["prompts"]:
            if prompt["key"] == "virtue_ratings":
                prompt["virtues"] = focus

    return meta


@app.get("/")
def today_view(request: Request):
    today = _today()
    today_str = today.isoformat()
    day = db.get_day(today_str)
    streak = db.compute_streak(today)
    strip = db.week_strip(today)
    cfg = load_config()
    now_str = datetime.now().strftime("%H:%M")

    if not day["morning"]:
        default_side = "am"
    elif not day["evening"]:
        default_side = "pm"
    else:
        default_side = "pm"

    return templates.TemplateResponse(
        "today.html",
        {
            "request": request,
            "active": "today",
            "today_str": today_str,
            "today_label": f"{today:%A, %B} {today.day}",
            "morning": day["morning"],
            "evening": day["evening"],
            "streak": streak,
            "week_strip": strip,
            "cfg": cfg,
            "now_str": now_str,
            "default_side": default_side,
        },
    )


@app.get("/entry/{session}")
def entry_form(request: Request, session: str, date: str | None = None):
    if session not in SESSION_META:
        return RedirectResponse("/", status_code=302)

    entry_date = date or _today().isoformat()
    existing = db.get_entry(entry_date, session)

    context_recap = None
    if session == "evening":
        morning_entry = db.get_entry(entry_date, "morning")
        if morning_entry:
            context_recap = morning_entry

    meta = _session_meta_for_request(session, entry_date)

    return templates.TemplateResponse(
        "entry_form.html",
        {
            "request": request,
            "active": "today",
            "session": session,
            "meta": meta,
            "entry_date": entry_date,
            "existing": existing or {},
            "existing_json": json.dumps(existing or {}),
            "context_recap": context_recap,
        },
    )


@app.post("/entry/{session}")
async def submit_entry(request: Request, session: str):
    if session not in SESSION_META:
        return RedirectResponse("/", status_code=302)

    form = await request.form()
    entry_date = form.get("entry_date") or _today().isoformat()
    meta = _session_meta_for_request(session, entry_date)

    data: dict = {}
    for prompt in meta["prompts"]:
        key = prompt["key"]
        raw = form.get(key, "")
        if prompt["type"] in ("chips", "multi_choice"):
            try:
                items = json.loads(raw) if raw else []
            except json.JSONDecodeError:
                items = []
            items = [i.strip() for i in items if isinstance(i, str) and i.strip()]
            max_items = prompt.get("max_items")
            if max_items:
                items = items[:max_items]
            data[key] = items
        elif prompt["type"] == "virtue_scale":
            try:
                ratings = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                ratings = {}
            data[key] = {
                str(k): int(v)
                for k, v in ratings.items()
                if str(v).isdigit() and str(k) in prompt.get("virtues", [])
            }
        elif prompt["type"] == "scale":
            data[key] = int(raw) if str(raw).isdigit() else None
        else:
            data[key] = raw.strip()

    db.save_entry(entry_date, session, data)

    if entry_date == _today().isoformat():
        return RedirectResponse("/", status_code=303)
    return RedirectResponse(f"/timeline/{entry_date}", status_code=303)


@app.get("/timeline")
def timeline_view(request: Request):
    days = db.list_days(limit=90)
    return templates.TemplateResponse(
        "timeline.html", {"request": request, "active": "timeline", "days": days}
    )


@app.get("/timeline/{entry_date}")
def timeline_detail(request: Request, entry_date: str):
    day = db.get_day(entry_date)
    return templates.TemplateResponse(
        "timeline_detail.html",
        {
            "request": request,
            "active": "timeline",
            "entry_date": entry_date,
            "morning": day["morning"],
            "evening": day["evening"],
        },
    )


@app.get("/goals")
def goals_view(request: Request):
    goals = db.list_goals()
    return templates.TemplateResponse(
        "goals.html",
        {
            "request": request,
            "active": "goals",
            "goals": goals,
            "today_str": _today().isoformat(),
        },
    )


@app.post("/goals")
async def create_goal(request: Request):
    form = await request.form()
    db.create_goal(
        title=form.get("title", ""),
        deadline_date=form.get("deadline_date") or None,
        timeframe_label=form.get("timeframe_label") or None,
    )
    return RedirectResponse("/goals", status_code=303)


@app.post("/goals/{goal_id}/status")
async def update_goal_status(request: Request, goal_id: int):
    form = await request.form()
    db.update_goal_status(goal_id, form.get("status", ""))
    return RedirectResponse("/goals", status_code=303)


@app.post("/goals/{goal_id}/delete")
def delete_goal(goal_id: int):
    db.delete_goal(goal_id)
    return RedirectResponse("/goals", status_code=303)


@app.get("/virtues")
def virtues_view(request: Request):
    virtues = db.list_virtues()
    return templates.TemplateResponse(
        "virtues.html",
        {"request": request, "active": "virtues", "virtues": virtues},
    )


@app.post("/virtues")
async def add_virtue(request: Request):
    form = await request.form()
    db.add_virtue(form.get("name", ""))
    return RedirectResponse("/virtues", status_code=303)


@app.post("/virtues/{virtue_id}/archive")
def archive_virtue(virtue_id: int):
    db.archive_virtue(virtue_id)
    return RedirectResponse("/virtues", status_code=303)
