# Diverse-futures web app

A small web front for the scenario pipeline: preset briefings regenerated
daily from live GDELT data, plus custom runs (pick countries, window,
horizon) behind a single-worker job queue. Only rendered output — briefs,
scenario JSON, the grounded problem — ever leaves the server; the domain,
encodings and grounding tables stay private.

## Run locally

```sh
./venv/bin/uvicorn app.web:app --port 8600
```

No password, presets generate on demand via the gallery buttons. All
state lands in `data/` (gitignored): the SQLite job store, one directory
per run, and the app's GDELT cache.

## Run for others (Docker)

```sh
APP_PASSWORD=something-shared docker compose up -d --build
```

Then share `http://<host>:8000` and the password. What the container
does differently from the local run:

- **Login gate** — `APP_PASSWORD` turns on a shared-password login
  (HMAC-signed cookie, 90 days; the signing secret persists in the data
  volume, so logins survive restarts).
- **Fresh gallery** — `PRESET_REFRESH=daily` enqueues today's briefing
  for every preset in `app/config.py` once the date rolls over (checked
  hourly, and at startup).
- **One volume** — everything mutable is under `/srv/data`.

For a public host, put a TLS proxy in front (Caddy makes this a
two-liner) or deploy the image to Fly.io/Railway and set `APP_PASSWORD`
as a secret. `GET /healthz` is unauthenticated for platform health checks.

## How it works

```
web.py     FastAPI routes + Jinja templates; validates inputs, dedupes
           runs by parameter hash (identical request => cached result)
worker.py  one daemon thread, one job at a time; runs each job as a
           `python -m app.runner <id>` subprocess, kills it on timeout
runner.py  grounds from GDELT (or uses the toy problem), then mirrors
           src/main.py stratum by stratum, updating progress in SQLite
db.py      the job store (SQLite, WAL) shared by all three processes
config.py  input caps, presets, job timeout
```

Runs live in `data/jobs/<id>/`: `result.json` (what the briefing page
renders), `briefs.md`, `scenarios.json`, the grounded `problem.pddl` and
the runner's `log.txt`.

## Knobs

| Env var | Default | Meaning |
|---|---|---|
| `APP_PASSWORD` | *(unset)* | shared login; unset = open access |
| `PRESET_REFRESH` | `off` (image sets `daily`) | auto-generate preset briefings |

Input caps (countries per basket, horizon, lookback, futures per
stratum) and the preset baskets are constants in `app/config.py`.
