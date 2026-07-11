"""The web app: precomputed preset briefings plus queued custom runs.

    uvicorn app.web:app          (from the repo root)

Routes:
    GET  /                      gallery: presets + recent runs
    GET  /new                   custom-run form
    POST /new                   validate, dedupe by parameter hash, enqueue
    POST /preset/{key}          enqueue today's briefing for a preset
    GET  /run/{id}              progress page -> briefing once done
    GET  /run/{id}/status.json  polled by the progress page
    GET  /run/{id}/file/{name}  briefs.md / scenarios.json / problem.pddl

Only rendered output ever leaves the server; the domain, encodings and
grounding tables stay private. Identical parameters hit the cache: as-of
anchoring makes a run a pure function of its inputs.
"""

import hmac
import json
import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from threading import Event

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import config, db, worker

sys.path.insert(0, str(config.SRC))
from gdelt_grounding import GdeltGrounder  # noqa: E402  (stdlib-only module)

COUNTRIES = sorted(GdeltGrounder.COUNTRY_NAMES.items(),
                   key=lambda kv: kv[1])  # (code, kebab-name), by name

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.filters["pretty"] = lambda name: str(name).replace("-", " ").title()

_stop = Event()

# shared-password gate: set APP_PASSWORD to require login (empty = open,
# for local use). The cookie carries an HMAC of a per-deployment secret
# persisted under data/, so logins survive restarts but not a secret wipe.
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
AUTH_COOKIE = "futures_auth"


def _auth_token():
    secret_file = config.DATA / "cookie-secret"
    config.DATA.mkdir(parents=True, exist_ok=True)
    if not secret_file.exists():
        secret_file.write_text(secrets.token_hex(32))
    key = secret_file.read_text().strip().encode()
    return hmac.new(key, b"authed", "sha256").hexdigest()


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    db.recover_interrupted()
    if APP_PASSWORD:
        app.state.auth_token = _auth_token()
    worker.start(_stop)
    worker.start_preset_refresh(_stop)
    yield
    _stop.set()


app = FastAPI(title="Diverse futures", lifespan=lifespan)


@app.middleware("http")
async def auth_gate(request: Request, call_next):
    open_paths = ("/login", "/healthz")
    if not APP_PASSWORD or request.url.path in open_paths:
        return await call_next(request)
    cookie = request.cookies.get(AUTH_COOKIE, "")
    if hmac.compare_digest(cookie, request.app.state.auth_token):
        return await call_next(request)
    return RedirectResponse("/login", status_code=303)


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/login")
def login_form(request: Request):
    return _page(request, "login.html", error=None)


@app.post("/login")
def login_submit(request: Request, password: str = Form("")):
    if not hmac.compare_digest(password, APP_PASSWORD):
        return _page(request, "login.html", error="wrong password")
    response = RedirectResponse("/", status_code=303)
    response.set_cookie(AUTH_COOKIE, request.app.state.auth_token,
                        max_age=90 * 24 * 3600, httponly=True, samesite="lax")
    return response


def _page(request, template, **ctx):
    return templates.TemplateResponse(request, template, ctx)


def _enqueue_or_reuse(params, preset=None):
    """Redirect to an existing run with these parameters (done or in
    flight) or create a new job."""
    existing = db.find_live_by_hash(db.param_hash(params))
    if existing:
        return RedirectResponse(f"/run/{existing['id']}", status_code=303)
    job_id = db.create_job(params, preset=preset)
    return RedirectResponse(f"/run/{job_id}", status_code=303)


def _job_title(job):
    if job.get("preset") and job["preset"] in config.PRESETS_BY_KEY:
        return config.PRESETS_BY_KEY[job["preset"]]["title"]
    params = json.loads(job["params"])
    if params["mode"] == "toy":
        return "Toy demo: Alden / Borvia / Cedra"
    names = [GdeltGrounder.pddl_name(c).replace("-", " ").title()
             for c in params["countries"]]
    return ", ".join(names)


@app.get("/")
def index(request: Request):
    presets = []
    for p in config.PRESETS:
        latest = db.latest_for_preset(p["key"])
        if latest:
            latest["params"] = json.loads(latest["params"])
        presets.append({**p, "latest": latest})
    recent = [{**j, "title": _job_title(j), "params": json.loads(j["params"])}
              for j in db.recent_jobs(12)]
    return _page(request, "index.html", presets=presets, recent=recent)


@app.get("/new")
def new_form(request: Request, error: str = None):
    return _page(request, "new.html", countries=COUNTRIES, cfg=config,
                 presets=config.PRESETS, error=error)


@app.post("/new")
def new_submit(request: Request,
               mode: str = Form("gdelt"),
               countries: list[str] = Form([]),
               days: int = Form(config.DEFAULT_DAYS),
               as_of: str = Form(""),
               horizon: int = Form(config.DEFAULT_HORIZON),
               per_stratum: int = Form(config.DEFAULT_PER_STRATUM)):
    def fail(msg):
        return _page(request, "new.html", countries=COUNTRIES, cfg=config,
                     presets=config.PRESETS, error=msg,
                     sel=set(countries), mode=mode)

    if mode not in ("gdelt", "toy"):
        return fail("unknown mode")
    if not (config.MIN_HORIZON <= horizon <= config.MAX_HORIZON):
        return fail(f"horizon must be {config.MIN_HORIZON}–{config.MAX_HORIZON}")
    if not (config.MIN_PER_STRATUM <= per_stratum <= config.MAX_PER_STRATUM):
        return fail(f"futures per stratum must be "
                    f"{config.MIN_PER_STRATUM}–{config.MAX_PER_STRATUM}")

    if mode == "gdelt":
        countries = sorted(set(countries))
        unknown = [c for c in countries if c not in GdeltGrounder.COUNTRY_NAMES]
        if unknown:
            return fail(f"unsupported countries: {', '.join(unknown)}")
        if not (config.MIN_COUNTRIES <= len(countries) <= config.MAX_COUNTRIES):
            return fail(f"pick {config.MIN_COUNTRIES}–{config.MAX_COUNTRIES} countries")
        if not (config.MIN_DAYS <= days <= config.MAX_DAYS):
            return fail(f"lookback must be {config.MIN_DAYS}–{config.MAX_DAYS} days")
        as_of = as_of.strip() or date.today().isoformat()
        try:
            parsed = date.fromisoformat(as_of)
        except ValueError:
            return fail("as-of must be a YYYY-MM-DD date")
        if parsed > date.today():
            return fail("as-of cannot be in the future")
        if parsed.year < 2014:
            return fail("GDELT daily exports reach back to 2014")

    params = db.canonical_params(mode, countries, days, as_of, horizon, per_stratum)
    return _enqueue_or_reuse(params)


@app.post("/preset/{key}")
def preset_run(key: str):
    preset = config.PRESETS_BY_KEY.get(key)
    if not preset:
        return RedirectResponse("/", status_code=303)
    params = db.canonical_params(
        "gdelt", preset["countries"], config.DEFAULT_DAYS,
        date.today().isoformat(), config.DEFAULT_HORIZON,
        config.DEFAULT_PER_STRATUM)
    return _enqueue_or_reuse(params, preset=key)


@app.get("/run/{job_id}")
def run_page(request: Request, job_id: str):
    job = db.get_job(job_id)
    if not job:
        return _page(request, "run.html", job=None, title="Unknown run")
    title = _job_title(job)
    if job["status"] == "done":
        result = json.loads((config.JOBS_DIR / job_id / "result.json").read_text())
        by_stratum = [
            {"name": name,
             "scenarios": [s for s in result["scenarios"] if s["stratum"] == name]}
            for name in result["strata"]]
        world = result.get("world") or []
        return _page(request, "briefing.html", job=job, title=title,
                     result=result, by_stratum=by_stratum,
                     hot=[w for w in world if w["status"] not in ("neutral", "cooperative")],
                     calm=[w for w in world if w["status"] in ("neutral", "cooperative")])
    progress = json.loads(job["progress"]) if job["progress"] else []
    return _page(request, "run.html", job=job, title=title, progress=progress,
                 queue_position=db.queue_position(job_id))


@app.get("/run/{job_id}/status.json")
def run_status(job_id: str):
    job = db.get_job(job_id)
    if not job:
        return JSONResponse({"status": "unknown"}, status_code=404)
    return JSONResponse({
        "status": job["status"],
        "progress": json.loads(job["progress"]) if job["progress"] else [],
        "queue_position": db.queue_position(job_id),
    })


DOWNLOADS = {
    "briefs.md": "text/markdown",
    "scenarios.json": "application/json",
    "problem.pddl": "text/plain",
}


@app.get("/run/{job_id}/file/{name}")
def run_file(job_id: str, name: str):
    if name not in DOWNLOADS or not db.get_job(job_id):
        return JSONResponse({"error": "not found"}, status_code=404)
    path = config.JOBS_DIR / job_id / name
    if not path.exists():
        return JSONResponse({"error": "not found"}, status_code=404)
    return FileResponse(path, media_type=DOWNLOADS[name], filename=name)
