import argparse
import json
import os
import sys
from datetime import date

from polyscene import ScenarioEngine

HERE = os.path.dirname(os.path.abspath(__file__))

# run me from anywhere: `python .../examples/cameo/main.py`. The topic is
# the package this file sits in, so its PARENT is what goes on the path —
# polyscene itself is pip-installed and needs no help.
sys.path.insert(0, os.path.dirname(HERE))
from cameo import CameoTopic  # noqa: E402


def main(args):

    # the world (a topic) and the machine that tells stories about it
    topic = CameoTopic(args.gdelt,
                       as_of=args.as_of,
                       history_weeks=args.history_weeks,
                       spread=args.spread or ())
    # -c overrides go straight to clingo, ahead of the encodings'
    # #const defaults: the tuning surface (weights, thresholds, pool
    # caps) and the topic's own switches, so an ablation arm is a flag
    # rather than an edit
    consts = [a for c in (args.const or ()) for a in ('-c', c)]
    generator = ScenarioEngine(topic, horizon=args.horizon,
                               solver_args=consts)

    # before solving, the complete clingo-ready program lands in
    # sandbox/, named for the window it tells and its horizon so
    # distinct runs of one day stop overwriting each other — every
    # solve is reproducible standalone: `clingo sandbox/<name>.lp`
    # (the dump's header carries a no-binary fallback invocation)
    sandbox = os.path.join(HERE, 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    stamp = f'{args.as_of or date.today().isoformat()}-h{args.horizon}'
    dump = os.path.join(sandbox, f'{stamp}.lp')
    with open(dump, 'w') as f:
        f.write(generator.lp_program)
    print(f'program: {dump}')

    # one call either way: the engine returns the ScenarioSet it
    # generated — one telling under the story tiers, many when the topic
    # was built asking for a spread (--spread)
    scenarios = generator.outcome(budget=args.budget, k=args.scenarios)
    if not scenarios:
        print("no sound story found: the window admits none, or the budget "
              "ran out before the first one (try a higher --budget)")
        return
    if args.ledger:
        lpath = dump[:-3] + '.ledger.json'
        with open(lpath, 'w') as f:
            json.dump(scenarios.ledger() if len(scenarios) > 1
                      else scenarios[0].ledger(), f, indent=1)
        print(f'ledger:  {lpath}')

    # the world once, then every telling, then how they differ —
    # printed, and kept beside the dump (<stamp>.md): the header carries
    # the day the run actually happened (the stamp is the WINDOW, which
    # --as-of can pin elsewhere), the narration sits fenced so the box
    # tables survive a markdown renderer
    text = scenarios.narrate()
    story = dump[:-3] + '.md'
    with open(story, 'w') as f:
        f.write(f'# polyscene [topic: cameo] — window {stamp}, '
                f'run {date.today().isoformat()}\n\n```text\n{text}\n```\n')
    print(f'story:   {story}')
    print(text)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='A realistic scenario of the observed world, as one story: '
                                            'six budgeted implausibility families gate what may be told '
                                            '(the polyscene engine + the cameo topic), stakes and breadth pick the story among '
                                            'the admissible; the solver itself elects the protagonist, '
                                            'the opposition and the supporting cast, record-gated. '
                                            'No probability is attached — a scenario is a '
                                            'realistic story, not a forecast.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', required=True, help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical)')
    p.add_argument('--history-weeks', type=int, default=0, help='weeks of GDELT history behind the data-derived rates: per-root rarity and the net ladder drift gate (default 0 — no walk, rarity priced from the instance week alone and the drift gate silent; CameoTopic\'s own default is 26, so a run driven from code walks unless told otherwise)')
    p.add_argument('--ledger', action='store_true', help='write the solve\'s machine-readable account next to the dump (<stamp>.ledger.json): cost vector, roles, premise, per-beat drivers, every implausibility charge — the triage record for reading many runs')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of solving PER SCENARIO — with --spread every round gets its own allowance, so K scenarios may take up to K budgets; the best story found stands in if a round\'s optimum is not proven in time (default 300)')
    p.add_argument('--spread', nargs='+', metavar='AXIS', help='generate MANY scenarios, each distinct on these feature axes (diversity is subjective — you pick the axes). The program\'s featureAxis/1 table names them: story_length, class_variety, cast_size, dyads_touched, relation_kinds, protagonist, antagonist (engine) + coercive_beats, conciliatory_beats, net_stance_drift, opening_sign, terminal_sign, focal_terminal_relation, settlement_mode, third_party_entry (this topic). Every round solves the full objective stack with the fingerprints already told forbidden, so each scenario is the BEST story left on unseen axis values, not an unranked one')
    p.add_argument('--scenarios', type=int, metavar='K', help='cap on how many scenarios come back, cheapest first: with --spread, K distinct-behaviour ones (default: all of them, within --budget). Without --spread there is nothing to enumerate — a run tells ONE story and K is ignored')
    p.add_argument('--const', action='append', metavar='NAME=VALUE', help='override an encoding #const, repeatable — passed to clingo as -c NAME=VALUE. Covers the engine tuning surface (charge weights, thresholds) and this topic\'s switches: b_freq and the other pool caps, and dyad_rarity=1 to price base-rate novelty on the pair\'s own record instead of the archive-wide root rate')
    main(p.parse_args())
