"""Run one incident backtest end to end: ground the board as it stood
BEFORE the incident, generate the k-story spread, and judge it against
the incident file's stated expectation.

Each file under incidents/ is one world incident and is self-contained:
its own GDELT panel (the cast the board is grounded over), its own
engine arguments (horizon, budget, k, spread axes, history walk), the
as-of dates to generate from (each strictly before the onset — the
lead-time axis), and the expectation the validator judges against. See
incidents/russia-ukraine-2022.json for the anatomy and README.md for
the design.

    venv/bin/python experiments/run.py experiments/incidents/russia-ukraine-2022.json
    venv/bin/python experiments/run.py experiments/incidents/*.json --budget 600
    venv/bin/python experiments/run.py ... --as-of 2022-02-17   # one lead only
    venv/bin/python experiments/run.py ... --arm all            # + the nulls
    venv/bin/python experiments/run.py ... --dry-run            # expressibility + plan, no solve
    venv/bin/python experiments/run.py ... --warm               # fetch every source, no solve

Three arms, because a hit rate with nothing to compare it against is
unreadable — k tellings over an h-beat window match something by
chance, and the nulls measure how often:

  polyscene   the engine: realism gates gate, the story tiers pick
  random      the SAME program with the objectives ignored
              (--opt-mode=ignore, randomized polarity) — an admissible
              telling nobody chose. Isolates what the objective stack
              is worth. A uniform random action sequence would prove
              nothing: it is not even admissible.
  base-rate   the engine not consulted at all: beats drawn from the
              pre-T event record ("more of the same, where it already
              happens"), closing board = the opening board unchanged
              (persistence). The forecaster's climatology baseline.

Results land in results/<incident>/<as-of>-h<h>-<arm>.json (the
machine record: beats, closing boards, verdicts — validator.py can
re-judge it without re-solving) with the narrated stories beside them
in .md for the engine arms. Compare arms only on cells every arm
produced a result for.
"""

import argparse
import itertools
import json
import os
import random as _random
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                  # validator
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'examples'))

import validator  # noqa: E402

ARMS = ('polyscene', 'random', 'base-rate')

#: what the closing board is read for: the escalation ladder, the ties
#: a terminal expectation may name, and the domestic outcome flags
TERMINAL_FLUENTS = ('tense', 'hostile', 'in-conflict', 'sanctions',
                    'occupies', 'partners', 'allied', 'talks',
                    'mobilized', 'reformed')


def iso_beats(scenario, grounder):
    """The telling's beats with arguments re-coded to ISO — the
    vocabulary the incident files and the validator speak. Population
    groups fold onto their country (syria-pop -> SYR)."""
    code = lambda name: grounder.to_code(
        str(name)[:-4] if str(name).endswith('-pop') else str(name))
    return [{'beat': i,
             'action': scenario._base(ai.action.name),
             'args': [code(p) for p in ai.actual_parameters]}
            for i, ai in enumerate(scenario.plan.actions, 1)]


def terminal_state(scenario, grounder):
    """The closing board, by replaying the plan over the task with
    unified_planning's simulator: {fluent: [ISO argument tuples that
    hold at the close]}, or (None, why) when the replay is not
    possible — the validator then reports "no opinion" rather than
    guessing."""
    try:
        from unified_planning.shortcuts import SequentialSimulator
        problem = scenario.task
        code = lambda name: grounder.to_code(
            str(name)[:-4] if str(name).endswith('-pop') else str(name))
        with SequentialSimulator(problem) as sim:
            state = sim.get_initial_state()
            for ai in scenario.plan.actions:
                nxt = sim.apply(state, ai)
                if nxt is None:
                    return None, f'beat not applicable in replay: {ai}'
                state = nxt
            out = {}
            for f in problem.fluents:
                if f.name not in TERMINAL_FLUENTS:
                    continue
                domains = [list(problem.objects(p.type))
                           for p in f.signature]
                held = [tuple(code(o.name) for o in objs)
                        for objs in itertools.product(*domains)
                        if state.get_value(f(*objs)).is_true()]
                if held:
                    out[f.name] = sorted(held)
            return out, None
    except Exception as e:                       # a replay must never
        return None, f'{type(e).__name__}: {e}'  # sink the run


def nominees(panel, k, seed):
    """One nominated protagonist per scenario: the panel shuffled on
    the cell's seed, then dealt round-robin. Distinct while the panel
    lasts, wrapping when k outruns it — so the k tellings are k
    different countries' stories rather than k versions of whichever
    country the record shouts loudest about."""
    order = list(panel)
    _random.Random(seed).shuffle(order)
    return [order[i % len(order)] for i in range(k)]


def engine_rows(make_topic, grounder, horizon, budget, k, picks,
                solver_args=()):
    """Generate with the engine (the treatment arm, or — with the
    objectives ignored — the sharp null) and digest every telling into
    the validator's shape.

    One solve per nominee, each its own grounding: `focalCountry` is
    written into the task, so the role is fixed before compilation and
    a spread of protagonists cannot come out of one solve. Each telling
    is therefore the best story about ITS country, and the k are
    independent — no banned-behaviour constraint carries between them,
    because there is no shared control to carry it."""
    from polyscene import ScenarioEngine, ScenarioSet
    told = []
    for focal in picks:
        topic = make_topic(focal)
        engine = ScenarioEngine(topic, horizon=horizon,
                                solver_args=solver_args)
        got = engine.outcome(budget=budget, k=1)
        if len(got):
            told.append(got[0])
        else:
            print(f"     nominee {focal}: no story in budget")
    scenarios = ScenarioSet(told, spread=topic.spread if picks else ())
    rows = []
    for s in scenarios:
        terminal, term_err = terminal_state(s, grounder)
        rows.append({'cost': s.cost,
                     'optimality_proven': s.optimality_proven,
                     'features': s.features,
                     'beats': iso_beats(s, grounder),
                     'terminal': terminal,
                     'terminal_error': term_err,
                     'ledger': s.ledger()})
    return rows, scenarios


def base_rate_rows(grounder, horizon, k, seed):
    """The climatology null: k tellings drawn from the pre-T record
    alone. Each beat samples an (actor, target, root) cell of the
    instance window's event counts, weighted by count, and speaks it
    as a uniformly chosen domain sibling of that root; roots the
    vocabulary cannot say are skipped (the engine is under the same
    constraint, so the comparison stays fair). The closing board is
    persistence — the opening ladder unchanged — which is exactly the
    climatology claim: more of the same, and nothing moves."""
    rng = _random.Random(seed)
    siblings = {}
    for action, root in validator.ROOT_OF.items():
        siblings.setdefault(root, []).append(action)
    freq = grounder.window_frequencies(grounder.as_of, grounder.days)
    cells = [((a, b, root), n) for (a, b, root), n in sorted(freq.items())
             if root in siblings and n > 0]
    ladder, _talks, _partners = grounder.window_relations()
    persistence = {}
    for (a, b), level in sorted(ladder.items()):
        if level != 'neutral':
            persistence.setdefault(level, []).append(sorted((a, b)))
    rows = []
    if not cells:
        return rows
    population = [c for c, _ in cells]
    weights = [n for _, n in cells]
    for _ in range(k):
        picks = rng.choices(population, weights=weights, k=horizon)
        beats = [{'beat': i,
                  'action': rng.choice(sorted(siblings[root])),
                  'args': [a, b]}
                 for i, (a, b, root) in enumerate(picks, 1)]
        rows.append({'cost': [], 'optimality_proven': None,
                     'features': {}, 'beats': beats,
                     'terminal': persistence, 'terminal_error': None})
    return rows


def run_incident(spec, args):
    from cameo import CameoTopic

    eng = dict(spec.get('engine', {}))
    horizon = args.horizon or eng.get('horizon', 5)
    budget = args.budget or eng.get('budget', 300)
    k = args.scenarios or eng.get('scenarios', 4)
    history = (args.history_weeks if args.history_weeks is not None
               else eng.get('history_weeks', 4))
    spread = eng.get('spread', [])
    as_ofs = [args.as_of] if args.as_of else spec['as_of']
    arms = list(ARMS) if args.arm == 'all' else [args.arm]
    onset = date.fromisoformat(spec['onset'])

    out_dir = os.path.join(args.out, spec['name'])
    os.makedirs(out_dir, exist_ok=True)

    print(f"\n=== {spec['name']} — {spec.get('title', spec['name'])}")
    print(f"    onset {spec['onset']}, panel {' '.join(spec['panel'])}, "
          f"horizon {horizon}, k={k}, budget {budget}s/scenario, "
          f"arms: {' '.join(arms)}")

    for as_of in as_ofs:
        lead = (onset - date.fromisoformat(as_of)).days
        if lead <= 0:
            print(f"  !! {as_of} is not before the onset — skipped "
                  f"(a backtest may only see data through T)")
            continue
        # deterministic per window, overridable: the null arms need a
        # seed and a run must be reproducible without remembering one
        seed = (args.seed if args.seed is not None
                else int(as_of.replace('-', '')))

        topic = CameoTopic(spec['panel'], as_of=as_of,
                           history_weeks=history, spread=spread)
        grounder = topic.grounder

        # one topic per nominee, all sharing this cell's grounder: the
        # GDELT windows are parsed once and memoized there, so the k
        # groundings cost a PDDL re-parse each and no network at all
        def make_topic(focal, _panel=spec['panel'], _as_of=as_of):
            t = CameoTopic(_panel, as_of=_as_of, history_weeks=history,
                           spread=spread, focal=focal)
            t.grounder = grounder
            return t

        # the era's view of the static gates, for the expressibility
        # check — BEFORE any network or solving, so a vocabulary gap
        # is announced in the first second, not after a cluster-hour
        traits = {'panel': list(grounder.countries),
                  'adjacent': sorted(sorted(p) for p in grounder.ADJACENT),
                  'major_powers': sorted(grounder.MAJOR_POWERS),
                  'strike_reach': sorted(grounder.MAJOR_POWERS
                                         | grounder.STRIKE_REACH)}
        gaps = validator.expressibility(spec['expect'], traits)
        for g_spec, why in gaps:
            print(f"  ?? vocabulary gap: {g_spec.get('action')} "
                  f"{g_spec.get('actor', g_spec.get('country'))}"
                  f"->{g_spec.get('target', '')}: {why}")
        if args.dry_run:
            print(f"  -- {as_of} (lead {lead}d): dry run, not solving")
            continue
        if args.warm:
            # ground() fetches everything a cell will read — the
            # window, the thin-dyad longer look, the history walk,
            # the GKG — into the shared per-day cache, so the
            # compute nodes never touch the network
            print(f"  -- {as_of} (lead {lead}d): warming caches "
                  f"(ground + record reads)...")
            topic.ground()
            continue

        for arm in arms:
            print(f"  -- {as_of} (lead {lead}d) [{arm}]: running...")
            scenarios = None
            # the same nominees for both engine arms: the null is the
            # same program with the objectives switched off, so it must
            # answer the same question — whose story, held constant
            picks = nominees(spec['panel'], k, seed)
            if arm in ('polyscene', 'random'):
                print(f"     nominees: {', '.join(picks)}")
            if arm == 'polyscene':
                rows, scenarios = engine_rows(make_topic, grounder, horizon,
                                              budget, k, picks)
            elif arm == 'random':
                rows, scenarios = engine_rows(
                    make_topic, grounder, horizon, budget, k, picks,
                    solver_args=('--opt-mode=ignore', '--sign-def=rnd',
                                 f'--seed={seed}'))
            else:
                rows = base_rate_rows(grounder, horizon, k, seed)

            verdicts, summary = validator.validate_set(
                rows, spec['expect'], traits)
            for row, v in zip(rows, verdicts):
                row['verdict'] = v

            result = {'incident': spec['name'], 'arm': arm,
                      'as_of': as_of, 'onset': spec['onset'],
                      'lead_days': lead, 'panel': spec['panel'],
                      'engine': {'horizon': horizon, 'budget': budget,
                                 'scenarios': k, 'spread': spread,
                                 'nominees': (picks if arm in
                                              ('polyscene', 'random') else []),
                                 'history_weeks': history,
                                 'seed': seed},
                      'expect': spec['expect'], 'traits': traits,
                      'scenarios': rows, 'summary': summary}
            stem = os.path.join(out_dir, f'{as_of}-h{horizon}-{arm}')
            with open(stem + '.json', 'w') as f:
                json.dump(result, f, indent=1)
            if scenarios is not None and len(scenarios):
                with open(stem + '.md', 'w') as f:
                    f.write(f"# {spec['name']} [{arm}] — window "
                            f"{as_of}, h{horizon}, run "
                            f"{date.today().isoformat()}\n\n"
                            f"```text\n{scenarios.narrate()}\n```\n")

            if not rows:
                print(f"     NO-STORY: the board admits none, or the "
                      f"budget ran out before the first one")
                continue
            for i, v in enumerate(verdicts, 1):
                fmt = lambda x: '—' if x is None else f'{x:.2f}'
                term = ''.join('T' if t['ok'] else '·' if t['ok'] is None
                               else 'F' for t in v['terminal'])
                flag = ('EXACT' if v['exact'] else
                        'predicted' if v['predicted'] else '')
                print(f"     scenario {i}: class {fmt(v['beat_class'])}  "
                      f"exact {fmt(v['beat_exact'])}  terminal [{term}]  "
                      f"{flag}")
            flag = ('EXACT' if summary['exact_at_k'] else
                    'HIT' if summary['hit_at_k'] else 'MISS')
            print(f"     ==> {flag} at k={summary['k']}  ({stem}.json)")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('incidents', nargs='+', metavar='INCIDENT.json',
                   help='incident file(s) to run — each is '
                        'self-contained: panel, engine args, '
                        'expectation')
    p.add_argument('--arm', choices=list(ARMS) + ['all'],
                   default='polyscene',
                   help='which arm to run (default polyscene; "all" '
                        'runs the nulls too — required before reading '
                        'any hit rate as evidence)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD',
                   help='run only this lead (default: every as-of in '
                        'the file)')
    p.add_argument('--horizon', type=int,
                   help='override the file\'s horizon (beats = weeks)')
    p.add_argument('--budget', type=float,
                   help='override the file\'s seconds/scenario')
    p.add_argument('--scenarios', type=int, metavar='K',
                   help='override the file\'s spread size k')
    p.add_argument('--history-weeks', type=int,
                   help='override the file\'s archive walk (each week '
                        'is 7 more GDELT daily files)')
    p.add_argument('--seed', type=int,
                   help='seed for the null arms (default: derived '
                        'from the as-of date, so reruns reproduce)')
    p.add_argument('--out', default=os.path.join(HERE, 'results'),
                   help='results directory (default: results/ beside '
                        'this script)')
    p.add_argument('--dry-run', action='store_true',
                   help='expressibility check and plan only — no '
                        'network, no solving')
    p.add_argument('--warm', action='store_true',
                   help='fetch every source the incident needs into '
                        'the shared cache (ground + record reads, no '
                        'solve) — run this on a networked node BEFORE '
                        'submitting a slurm sweep')
    args = p.parse_args()

    for path in args.incidents:
        with open(path) as f:
            spec = json.load(f)
        run_incident(spec, args)


if __name__ == '__main__':
    main()
