"""SQLite job store, shared by the web process, the worker thread and the
runner subprocess. Every helper opens its own short-lived connection (WAL
mode), so cross-process writes just work; the single-worker queue means
contention is negligible.

A job is one generation run. `params` is the canonical parameter dict
(JSON); `param_hash` makes runs cacheable — same parameters, same result.
`progress` is a JSON list of steps ({name, status, detail?, secs?}) the
runner updates as it goes.
"""

import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone

from .config import DATA, DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id          TEXT PRIMARY KEY,
    param_hash  TEXT NOT NULL,
    params      TEXT NOT NULL,
    preset      TEXT,
    status      TEXT NOT NULL DEFAULT 'queued',
    progress    TEXT,
    error       TEXT,
    created_at  TEXT NOT NULL,
    started_at  TEXT,
    finished_at TEXT
);
CREATE INDEX IF NOT EXISTS jobs_hash   ON jobs(param_hash, status);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, created_at);
"""


def _connect():
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def init_db():
    with _connect() as conn:
        conn.executescript(SCHEMA)


def canonical_params(mode, countries, days, as_of, horizon, per_stratum):
    """The cache key: one canonical dict per distinct run. Everything that
    can enqueue a job (form, preset button, auto-refresh) builds its
    parameters here so identical requests always collide on the hash."""
    return {
        "mode": mode,
        "countries": sorted(countries) if mode == "gdelt" else [],
        "days": days if mode == "gdelt" else None,
        "as_of": as_of if mode == "gdelt" else None,
        "horizon": horizon,
        "per_stratum": per_stratum,
    }


def param_hash(params):
    canonical = json.dumps(params, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def create_job(params, preset=None):
    job_id = uuid.uuid4().hex[:12]
    with _connect() as conn:
        conn.execute(
            "INSERT INTO jobs (id, param_hash, params, preset, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (job_id, param_hash(params), json.dumps(params), preset, _now()))
    return job_id


def get_job(job_id):
    with _connect() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    return dict(row) if row else None


def find_live_by_hash(h):
    """The most recent job with these parameters that is done or still on
    its way there — the cache/dedupe lookup. Failed runs don't count."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM jobs WHERE param_hash = ?"
            " AND status IN ('done', 'queued', 'running')"
            " ORDER BY created_at DESC LIMIT 1", (h,)).fetchone()
    return dict(row) if row else None


def latest_for_preset(key):
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM jobs WHERE preset = ? AND status != 'failed'"
            " ORDER BY created_at DESC LIMIT 1", (key,)).fetchone()
    return dict(row) if row else None


def recent_jobs(limit=20):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def queue_position(job_id):
    """1-based position among queued jobs, or None if not queued."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id FROM jobs WHERE status = 'queued' ORDER BY created_at").fetchall()
    for i, row in enumerate(rows):
        if row["id"] == job_id:
            return i + 1
    return None


def claim_next():
    """Atomically move the oldest queued job to running; None if idle."""
    with _connect() as conn:
        row = conn.execute(
            "UPDATE jobs SET status = 'running', started_at = ?"
            " WHERE id = (SELECT id FROM jobs WHERE status = 'queued'"
            "             ORDER BY created_at LIMIT 1)"
            " RETURNING *", (_now(),)).fetchone()
    return dict(row) if row else None


def set_progress(job_id, steps):
    with _connect() as conn:
        conn.execute("UPDATE jobs SET progress = ? WHERE id = ?",
                     (json.dumps(steps), job_id))


def finish(job_id, status, error=None):
    with _connect() as conn:
        conn.execute(
            "UPDATE jobs SET status = ?, error = ?, finished_at = ? WHERE id = ?",
            (status, error, _now(), job_id))


def fail_if_running(job_id, error):
    """Mark failed only if the runner didn't already record an outcome —
    the supervisor's cleanup for crashes and timeouts."""
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE jobs SET status = 'failed', error = ?, finished_at = ?"
            " WHERE id = ? AND status = 'running'", (error, _now(), job_id))
    return cur.rowcount > 0


def recover_interrupted():
    """On startup: a job left 'running' by a dead process failed with it;
    queued jobs survive the restart and the new worker picks them up."""
    with _connect() as conn:
        cur = conn.execute(
            "UPDATE jobs SET status = 'failed',"
            " error = 'interrupted by app restart', finished_at = ?"
            " WHERE status = 'running'", (_now(),))
    return cur.rowcount
