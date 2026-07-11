"""The queue supervisor: one daemon thread, one job at a time.

Each claimed job runs as a `python -m app.runner <id>` subprocess (own
session, stdout+stderr into the job dir's log.txt) so the solver can be
killed on timeout and a crash never reaches the web process. The runner
records its own success/failure in the DB; the supervisor only cleans up
after crashes, kills and timeouts via fail_if_running().
"""

import os
import signal
import subprocess
import sys
import threading
from datetime import date

from . import config, db
from .config import JOBS_DIR, JOB_TIMEOUT_S, ROOT


def _log_tail(path, lines=5):
    try:
        return "\n".join(path.read_text().strip().splitlines()[-lines:])
    except OSError:
        return ""


def _run_job(job):
    jobdir = JOBS_DIR / job["id"]
    jobdir.mkdir(parents=True, exist_ok=True)
    logpath = jobdir / "log.txt"
    with open(logpath, "w") as log:
        proc = subprocess.Popen(
            [sys.executable, "-m", "app.runner", job["id"]],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True)
        try:
            rc = proc.wait(timeout=JOB_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            db.fail_if_running(job["id"],
                               f"timed out after {JOB_TIMEOUT_S // 60} minutes")
            return
    if rc != 0:
        db.fail_if_running(job["id"],
                           f"runner exited with code {rc}\n{_log_tail(logpath)}")


def _loop(stop: threading.Event):
    while not stop.is_set():
        job = db.claim_next()
        if job is None:
            stop.wait(2)
            continue
        try:
            _run_job(job)
        except Exception as e:  # supervisor must survive anything
            db.fail_if_running(job["id"], f"worker error: {e}")


def start(stop: threading.Event):
    thread = threading.Thread(target=_loop, args=(stop,),
                              name="job-worker", daemon=True)
    thread.start()
    return thread


def _enqueue_missing_presets():
    """Queue today's briefing for every preset that doesn't have one yet
    (done or in flight) — the parameter hash is the dedupe."""
    for p in config.PRESETS:
        params = db.canonical_params(
            "gdelt", p["countries"], config.DEFAULT_DAYS,
            date.today().isoformat(), config.DEFAULT_HORIZON,
            config.DEFAULT_PER_STRATUM)
        if not db.find_live_by_hash(db.param_hash(params)):
            db.create_job(params, preset=p["key"])


def _refresh_loop(stop: threading.Event):
    while not stop.is_set():
        try:
            _enqueue_missing_presets()
        except Exception:
            pass  # DB hiccup: retry next hour
        stop.wait(3600)


def start_preset_refresh(stop: threading.Event):
    """PRESET_REFRESH=daily keeps the gallery fresh: an hourly check that
    enqueues today's preset briefings once the date rolls over (and on
    startup, covering restarts). Off by default for local use."""
    if os.environ.get("PRESET_REFRESH", "off").lower() != "daily":
        return None
    thread = threading.Thread(target=_refresh_loop, args=(stop,),
                              name="preset-refresh", daemon=True)
    thread.start()
    return thread
