"""Execute one generation job, in its own process.

Spawned by the worker supervisor as `python -m app.runner <job_id>` so a
hung solve can be killed from outside and a crash can't take the web
process down. Mirrors src/main.py's pipeline — ground (or take the toy
problem), pick strata, one FBI run per stratum — but updates the job row
between strata and writes everything the briefing page needs into the
job directory:

    data/jobs/<id>/problem.pddl(.json)  the grounded instance (gdelt mode)
    data/jobs/<id>/scenarios.json       raw per-future records
    data/jobs/<id>/briefs.md            the analyst document
    data/jobs/<id>/result.json          structured payload for the UI
"""

import json
import sys
import time
import traceback

from .config import DATA, JOBS_DIR, SRC, TOY_PROBLEM
from . import db

sys.path.insert(0, str(SRC))

from unified_planning.io import PDDLReader                    # noqa: E402
from unified_planning.shortcuts import get_environment        # noqa: E402
get_environment().credits_stream = None

from fbi_ext import init_fbi, ForbiddenBehaviorSMTPlanner     # noqa: E402
from gdelt_grounding import GdeltGrounder                     # noqa: E402
from narrate import Narrator                                  # noqa: E402
from scenario import Scenario, Portfolio                      # noqa: E402
from main import DOMAIN, build_dims, pick_strata              # noqa: E402


def _step(steps, job_id, name, status, **extra):
    for s in steps:
        if s["name"] == name:
            s["status"] = status
            s.update(extra)
            break
    else:
        steps.append({"name": name, "status": status, **extra})
    db.set_progress(job_id, steps)


def _ground(params, jobdir, steps, job_id):
    """GDELT-ground into the job dir; returns (problem path, world panel)."""
    # keep the app's downloads inside the persistent state dir (one volume
    # in the container); CLI runs keep using src/gdelt-cache
    GdeltGrounder.CACHE_DIR = DATA / "gdelt-cache"
    _step(steps, job_id, "grounding", "running")
    t0 = time.monotonic()
    problem = jobdir / "problem.pddl"
    stats = GdeltGrounder(params["countries"], days=params["days"],
                          as_of=params["as_of"]).ground(problem)
    world = [{"pair": dyad,
              "names": " – ".join(GdeltGrounder.pddl_name(c) for c in dyad.split("-")),
              "status": s["status"]}
             for dyad, s in stats.items() if dyad not in ("protests", "traits")]
    # mirror the grounder's unrest rule: stats lists every country's
    # protest count/share, discontent is the thresholded subset
    protests = [GdeltGrounder.pddl_name(c)
                for c, v in sorted(stats.get("protests", {}).items())
                if v["count"] >= GdeltGrounder.PROTEST_MIN
                and v["share"] >= GdeltGrounder.PROTEST_SHARE]
    named = [f'{w["pair"]} {w["status"]}' for w in world if w["status"] != "neutral"]
    _step(steps, job_id, "grounding", "done", secs=round(time.monotonic() - t0, 1),
          detail="; ".join(named) if named else "all dyads neutral")
    return problem, world, protests


def run(job_id):
    job = db.get_job(job_id)
    if not job:
        raise SystemExit(f"no such job: {job_id}")
    params = json.loads(job["params"])
    jobdir = JOBS_DIR / job_id
    jobdir.mkdir(parents=True, exist_ok=True)

    steps = []
    t_start = time.monotonic()
    init_fbi()

    if params["mode"] == "gdelt":
        problem, world, protests = _ground(params, jobdir, steps, job_id)
    else:
        problem, world, protests = TOY_PROBLEM, None, None

    task = PDDLReader().parse_problem(DOMAIN, str(problem))
    scheme, strata = pick_strata("auto", task)
    for name, _ in strata:
        _step(steps, job_id, name, "pending")

    scenarios, timings = [], {}
    for stratum, shape in strata:
        _step(steps, job_id, stratum, "running")
        t0 = time.monotonic()
        stratum_task = PDDLReader().parse_problem(DOMAIN, str(problem))
        planner = ForbiddenBehaviorSMTPlanner(
            stratum_task, build_dims(shape),
            horizon_length=params["horizon"], horizon_planning_mode=True)
        plans = planner.plan(params["per_stratum"])
        narrator = Narrator(stratum_task)
        scenarios += [Scenario(stratum_task, plan, stratum, narrator)
                      for plan in plans]
        timings[stratum] = round(time.monotonic() - t0, 1)
        _step(steps, job_id, stratum, "done", secs=timings[stratum],
              detail=f'{len(plans)}/{params["per_stratum"]} futures')

    portfolio = Portfolio(task, scenarios, strata, params["horizon"])
    portfolio.save(jobdir / "scenarios.json", jobdir / "briefs.md")

    result = {
        "params": params,
        "scheme": scheme,
        "strata": [name for name, _ in strata],
        "setting": portfolio.setting,
        "world": world,
        "protests": protests,
        "scenarios": [s.to_dict() for s in portfolio.scenarios],
        "requested": params["per_stratum"] * len(strata),
        "timings": timings | {"total": round(time.monotonic() - t_start, 1)},
    }
    (jobdir / "result.json").write_text(json.dumps(result, indent=2))
    db.finish(job_id, "done")


def main():
    job_id = sys.argv[1]
    try:
        run(job_id)
    except Exception:
        tb = traceback.format_exc()
        print(tb, file=sys.stderr)
        db.finish(job_id, "failed", error=tb.strip().splitlines()[-1])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
