"""A simulator for the cameo world — so that scenario search can run its
REAL first step against it.

Why this exists. Scenario search needs a simulation model: a box of
uncertain parameters, a cheap mapping to numeric indicators, and a
budget of a hundred thousand evaluations. polyscene's cameo topic is
none of those. It is a PDDL world plus a page of ASP rules, and one
"evaluation" is a three-hundred-second optimising solve — so the
paper's step one, run against the engine directly, would take about
two years. `bridge.py` works around that by reading the boundary off a
sample of tellings the engine already produced, which is the honest
fallback and also the weak one: a sampled boundary reaches only as far
as the sample did.

This module removes the workaround. It is a stochastic generative model
of the same board — the 2026-01-01 six-power instance, its opening
ladder, its class table, its escalation levels — parameterised by five
**driving forces**, and it emits the same `feature(Axis, Value)` vector
`encodings-v3/features.lp` computes. A run costs well under a
millisecond, so step one runs at the paper's own budget.

**It is a surrogate, and the distinction is the point of the
experiment.** The simulator is not the cameo world:

  * polyscene's cloud is what the ASP world ADMITS — every telling has
    passed the realism families, the pool caps, the motivation gate.
  * the simulator's cloud is what a stochastic process PRODUCES — it
    respects the ladder and a coarse intensity precondition and nothing
    else. No conciliation needs a driver here. No implausibility is
    ever charged.

So the simulator can reach feature vectors the engine would refuse, and
scenario search running over it can name futures the world does not
admit. That is not a flaw to be apologised for — it is exactly the
failure mode the paper found in generic archetypes, reproduced with a
model behind it, and it is measurable: score the simulator's scenarios
for plausibility against polyscene's admitted cloud and the ones that
are out of bounds show up as distance.

The five driving forces are the object polyscene does not have. Its
drivers (`encodings-v3/drivers.lp`) are per-beat motivations — reasons
attached to beats after the fact. A driving force in the scenario
planning sense is an input you vary, and the whole scenario is its
consequence. These are that:

    escalation    how readily the board reaches for coercion
    reciprocity   how strongly a beat answers the one before it
    polarisation  whether pressure concentrates on hot dyads or spreads
    third_party   how often an outside power is drawn in
    volatility    how readily the board swings sign
    horizon       how far out the window looks

The last one is a driving force in the same sense as the others and is
searched alongside them, because the cloud it is compared against — the
shipped horizon sweep — spans horizons five to ten. Holding the
simulator at one horizon while the engine's tellings range over six
would charge the difference in story length to the other five forces.

Everything below the parameter block is the board's own data, read off
`topics/cameo/` and the shipped h7 dump.
"""

import random
from itertools import combinations

from .space import Outcome, Parameter, Problem, Space, replicated

# --- the board -----------------------------------------------------------
#
# The 2026-01-01 six-power instance, as compiled into
# experiments/horizon-sweep-2026-v3/results/2026-01-01-h7.lp.

COUNTRIES = ('china', 'iran', 'israel', 'russia', 'ukraine', 'united_states')

#: the ranked relation ladder (geopolitics.lp: ladderRank/2)
LADDER = ('neutral', 'tense', 'hostile', 'in_conflict')

#: opening rungs, per unordered pair; everything unlisted opens neutral
OPENING = {
    ('china', 'israel'): 2,
    ('iran', 'israel'): 2,
    ('iran', 'ukraine'): 2,
    ('russia', 'ukraine'): 2,
}

#: standing affinities, which decide who is drawn in as a third party
PARTNERS = (('china', 'iran'), ('china', 'russia'), ('china', 'united_states'),
            ('israel', 'united_states'), ('ukraine', 'united_states'))
ALLIED = (('israel', 'united_states'),)

#: the escalation classes and their rungs (the driver's LADDER_LEVEL
#: table, as compiled: escalationLevel/2). Sign-pos by
#: geopolitics.lp:64 -- actionSign(N,pos) :- escalationLevel(N,L), L>=1.
COERCIVE = {
    'backslide': 1, 'defect_to': 1, 'divert': 1, 'reject_mediation': 1,
    'renounce_alliance': 1,
    'arm_ally': 2, 'arm_partner': 2, 'counter_sanctions': 2, 'crackdown': 2,
    'cut_aid': 2, 'cut_ties': 2, 'demand': 2, 'expel_diplomats': 2,
    'exploit_occupation': 2, 'impose_sanctions': 2, 'mobilize': 2,
    'press_demands': 2, 'sanction_dependent': 2, 'sanction_supplier': 2,
    'targeted_sanctions': 2, 'threaten': 2,
    'covert_op': 3, 'skirmish': 3,
    'atrocity': 4, 'attack': 4, 'crush_uprising': 4, 'join_war': 4,
    'liberate': 4, 'occupy': 4, 'offensive': 4, 'strike': 4,
}

#: the conciliatory classes (thawClass/talkClass; sign-neg, no rung)
CONCILIATORY = ('answer_appeal', 'deescalate', 'deescalate_relief',
                'forge_ties', 'form_alliance', 'lift_sanctions', 'negotiate',
                'provide_aid', 'consult', 'summit')

#: classes that bring a third power in, by sign
THIRD_PARTY_COERCIVE = ('back_ally', 'arm_ally', 'arm_partner', 'join_war',
                        'condemn_aggression')
THIRD_PARTY_CONCILIATORY = ('mediate', 'mediate_conflict')

#: which relation fluent each class writes, for relation_kinds
WRITES = {
    'impose_sanctions': 'sanctions', 'targeted_sanctions': 'sanctions',
    'sanction_dependent': 'sanctions', 'sanction_supplier': 'sanctions',
    'counter_sanctions': 'sanctions', 'lift_sanctions': 'sanctions',
    'mobilize': 'mobilized', 'negotiate': 'talks', 'consult': 'talks',
    'summit': 'talks', 'forge_ties': 'partners', 'form_alliance': 'allied',
    'renounce_alliance': 'allied', 'defect_to': 'allied',
    'cut_ties': 'partners', 'provide_aid': 'aid', 'cut_aid': 'aid',
    'occupy': 'occupies', 'attack': 'in_conflict', 'offensive': 'in_conflict',
    'join_war': 'in_conflict', 'strike': 'in_conflict',
}

PAIRS = tuple(tuple(sorted(p)) for p in combinations(COUNTRIES, 2))
_AFFINITY = {tuple(sorted(p)) for p in PARTNERS + ALLIED}


def _key(a, b):
    return (a, b) if a < b else (b, a)


# --- the model -----------------------------------------------------------

def run(escalation=0.5, reciprocity=0.5, polarisation=0.5, third_party=0.2,
        volatility=0.2, horizon=7, seed=None):
    """One telling of the board, as a beat list and a feature vector.

    Each step picks a sign, a dyad and a class, applies the effect, and
    records the beat. The three choices are where the driving forces
    enter, and nothing else is stochastic.
    """
    rng = random.Random(seed)
    rung = {p: OPENING.get(p, 0) for p in PAIRS}
    opening_rung = dict(rung)
    written = set()
    beats = []

    last_pair, last_sign = None, None
    for step in range(1, horizon + 1):
        # --- the sign: coercive or conciliatory, and whether to swing
        coercive = rng.random() < escalation
        if last_sign is not None and rng.random() < volatility:
            coercive = not last_sign
        # --- the dyad: hot pairs pull under polarisation, the previous
        # beat's pair pulls under reciprocity
        weights = []
        for p in PAIRS:
            w = 1.0 + 4.0 * polarisation * rung[p]
            if p == last_pair:
                w += 8.0 * reciprocity
            elif last_pair and (set(p) & set(last_pair)):
                w += 3.0 * reciprocity
            weights.append(w)
        pair = rng.choices(PAIRS, weights=weights)[0]
        source, target = (pair if rng.random() < 0.5 else (pair[1], pair[0]))

        # --- the class, under the ladder's own ceiling: a rung you have
        # not climbed to is a rung you cannot strike from
        participants = [source, target]
        drawn_in = rng.random() < third_party
        if coercive:
            ceiling = min(4, rung[pair] + 2)
            menu = [c for c, level in COERCIVE.items() if level <= ceiling]
            # the hotter the board runs, the higher up the menu it reaches
            level_weight = lambda c: 1.0 + 3.0 * escalation * (COERCIVE.get(c, 2) - 1)
            if drawn_in:
                # the entering power is still bound by the rung: a third
                # party joins a war that exists, it does not start one
                menu = [c for c in THIRD_PARTY_COERCIVE
                        if COERCIVE.get(c, 2) <= ceiling]
                menu = menu or ['condemn_aggression']
            klass = rng.choices(menu, weights=[level_weight(c) for c in menu])[0]
            intensity = COERCIVE.get(klass, 2)
        else:
            menu = (list(THIRD_PARTY_CONCILIATORY) if drawn_in
                    else list(CONCILIATORY))
            klass = rng.choice(menu)
            intensity = 0

        if drawn_in:
            outside = [c for c in COUNTRIES if c not in participants]
            pull = [4.0 if (_key(c, target) in _AFFINITY
                            or _key(c, source) in _AFFINITY) else 1.0
                    for c in outside]
            third = rng.choices(outside, weights=pull)[0]
            participants.append(third)
            # back_ally(X, S, T) projects as directed(back_ally, X, S):
            # the power that enters acts against the one already acting
            source, target = third, source

        # --- the effect on the ladder, and what the beat wrote
        before = rung[pair]
        if coercive:
            rung[pair] = min(3, before + 1)
        else:
            rung[pair] = max(0, before - 1)
        if rung[pair] != before:
            written.add(LADDER[rung[pair]])
            written.add(LADDER[before])
        if klass in WRITES:
            written.add(WRITES[klass])

        beats.append({'step': step, 'class': klass, 'source': source,
                      'target': target, 'participants': tuple(participants),
                      'sign': 'pos' if coercive else 'neg',
                      'intensity': intensity, 'pair': pair,
                      'moved': rung[pair] - before})
        last_pair, last_sign = pair, coercive

    return beats, features(beats, rung, opening_rung, written)


def features(beats, rung, opening_rung, written):
    """The beat list read as `encodings-v3/features.lp` reads a telling.

    Two of these have a shape worth stating, because getting them wrong
    would silently misalign the two clouds:

    * `dyads_touched` counts pairs among everyone INVOLVED in a beat,
      not just the actor and target — `world.lp:113` makes every pair of
      involved agents interact, so a three-power beat touches three
      dyads.
    * `net_stance_drift` counts the DIRECTED shifts, and the topic
      stores its ladder fluent both ways round, so one pair moving one
      rung registers twice. Every value the engine has ever emitted on
      this axis is even, which is the check that this is right.
    """
    touched, cast, classes = set(), set(), set()
    drift, peak = 0, 0
    for beat in beats:
        for a, b in combinations(sorted(beat['participants']), 2):
            touched.add((a, b))
        cast.add(beat['source'])
        classes.add(beat['class'])
        drift += 2 * (1 if beat['moved'] > 0 else -1 if beat['moved'] < 0 else 0)
        peak = max(peak, beat['intensity'])
    changed = {LADDER[opening_rung[p]] for p in PAIRS if rung[p] != opening_rung[p]}
    changed |= {LADDER[rung[p]] for p in PAIRS if rung[p] != opening_rung[p]}
    return {
        'story_length': float(len(beats)),
        'class_variety': float(len(classes)),
        'cast_size': float(len(cast)),
        'dyads_touched': float(len(touched)),
        'relation_kinds': float(len(written | changed)),
        'coercive_beats': float(sum(1 for b in beats if b['sign'] == 'pos')),
        'conciliatory_beats': float(sum(1 for b in beats if b['sign'] == 'neg')),
        'net_stance_drift': float(drift),
        'peak_intensity': float(peak),
    }


def model(escalation, reciprocity, polarisation, third_party, volatility,
          horizon=7, seed=None):
    """The simulator as scenario search consumes it."""
    return run(escalation, reciprocity, polarisation, third_party, volatility,
               horizon=int(horizon), seed=seed)[1]


#: the five driving forces, as a box to search
SPACE = Space((Parameter('escalation', 0.0, 1.0),
               Parameter('reciprocity', 0.0, 1.0),
               Parameter('polarisation', 0.0, 1.0),
               Parameter('third_party', 0.0, 0.6),
               Parameter('volatility', 0.0, 0.6),
               Parameter('horizon', 5, 10, integer=True)))

#: the epsilons say what counts as the same scenario on each axis. These
#: are counts of beats and dyads over a seven-beat window, so a whole
#: unit is the finest difference that means anything; the drift axis
#: moves in twos, so its unit is two.
AXIS_SCALE = {'dyads_touched': (15.0, 1.0), 'net_stance_drift': (14.0, 2.0),
              'coercive_beats': (12.0, 1.0), 'conciliatory_beats': (12.0, 1.0),
              'cast_size': (6.0, 1.0), 'class_variety': (12.0, 1.0),
              'relation_kinds': (12.0, 1.0), 'peak_intensity': (4.0, 1.0),
              'story_length': (12.0, 1.0)}


def outcomes(*axes):
    """Two (or more) feature axes as `Outcome`s, with the scale and
    epsilon each one's own units imply."""
    return tuple(Outcome(a, scale=AXIS_SCALE[a][0], epsilon=AXIS_SCALE[a][1])
                 for a in axes)


def problem(*axes, replications=10, seed=0):
    """The cameo simulator as a `Problem` scenario search can search."""
    axes = axes or ('dyads_touched', 'net_stance_drift')
    return Problem(space=SPACE, outcomes=outcomes(*axes),
                   model=replicated(model, n=replications, seed=seed))
