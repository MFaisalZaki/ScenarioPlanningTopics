"""Render generated scenarios as analyst-readable prose briefs.

Deterministic template rendering, no LLM in the loop: a headline derived
from the stratum and the decisive events, a setting paragraph derived from
the problem's initial state, one sentence per event (annotated with economy
movements, read off the simulated states), and a closing paragraph locating
the world at horizon end. Everything is computed from the task and the
simulation, not from string-matching the action list, so it keeps working
when the problem file changes (e.g. GDELT-grounded countries).

Kept separate from generation so a later LLM pass can rewrite the wording
without touching the pipeline; the JSON keeps the raw action strings for
traceability.
"""

from itertools import combinations

# relation levels, most severe first; text for the landing paragraph
LEVELS = ['in-conflict', 'hostile', 'tense', 'cooperative', 'neutral']
LEVEL_TEXT = {
    'in-conflict': '{a} and {b} are at war',
    'hostile':     '{a} and {b} are locked in a hostile standoff',
    'tense':       'relations between {a} and {b} are tense',
    'cooperative': '{a} and {b} are cooperating',
}

# one sentence per event; {0}, {1}, ... are prettified action parameters
TEMPLATES = {
    'demand':           "{0} presses demands on {1}, souring relations",
    'divert':           "facing unrest at home, {0}'s leadership manufactures a dispute with {1} to rally the public",
    'condemn':          "{0} publicly condemns the repression in {1}, and relations sour",
    'threaten':         "{0} issues open threats against {1} — relations turn hostile and channels close",
    'impose-sanctions': "{0} imposes sanctions on {1}, biting into its economy and stoking popular discontent",
    'mobilize':         "{0} mobilizes its forces against {1}",
    'back-ally':        "{0} comes to the defense of its ally {2}, turning openly hostile toward {1}",
    'attack':           "{0}'s forces cross the border into {1}: open war",
    'strike':           "{0} launches long-range strikes against {1}: open war",
    'offensive':        "{0} presses a sustained offensive against {1}, grinding both war chests and deepening war-weariness",
    'consult':          "{0} and {1} open direct talks",
    'mediate':          "{0} steps in to mediate between {1} and {2}, reopening channels",
    'mediate-conflict': "{0} brokers wartime talks between {1} and {2}",
    'ceasefire':        "a ceasefire takes hold between {0} and {1}",
    'deescalate':       "{0} steps back from confrontation with {1}",
    'negotiate':        "{0} and {1} talk their dispute back down to normal relations",
    'provide-aid':      "{0} extends aid to {1}, drawing the two closer",
    'protest':          "protests break out across {1}",
    'crackdown':        "{0} cracks down on the protests",
    'concede':          "{0} concedes to the protesters and enacts reforms",
}

# events whose economy movements are worth annotating in-line
ECON_EVENTS = {'impose-sanctions', 'mobilize', 'attack', 'strike',
               'offensive', 'provide-aid'}


# full country names that take the definite article in prose
ARTICLE_NAMES = {'United States', 'United Kingdom', 'Netherlands',
                 'Philippines'}


def pretty(name):
    """alden -> Alden, united-states -> the United States, mda -> MDA,
    borvia-pop -> Borvia's population."""
    name = str(name)
    if name.endswith('-pop'):
        return pretty(name[:-4]) + "'s population"
    if len(name) == 3 and '-' not in name:
        return name.upper()   # a code the naming table doesn't cover
    full = ' '.join(w.capitalize() for w in name.split('-'))
    return 'the ' + full if full in ARTICLE_NAMES else full


def _countries(task):
    return [o for o in task.all_objects if o.type.name == 'country']


def _true(task, state, fluent, *objs):
    return state.get_value(task.fluent(fluent)(*objs)).is_true()


def _econ(task, state, country):
    value = state.get_value(task.fluent('economy')(country)).constant_value()
    return str(int(value)) if value == int(value) else str(value)


def _has_economy(task):
    return any(f.name == 'economy' for f in task.fluents)


def _level(task, state, a, b):
    """The dyad's relation level (symmetric by invariant, one probe each)."""
    for level in LEVELS[:-1]:
        if _true(task, state, level, a, b) or _true(task, state, level, b, a):
            return level
    return 'neutral'


def _populations(task, init):
    """country -> its population group (problem convention: one each)."""
    groups = [o for o in task.all_objects if o.type.name == 'group']
    return {c: g for c in _countries(task) for g in groups
            if _true(task, init, 'population-of', g, c)}


def _sentence(text):
    text = text[0].upper() + text[1:] + '.'
    # AP-style possessive for names ending in s: "the United States' forces"
    return text.replace("s's ", "s' ")


def render_setting(task, init):
    """One line per country: traits, economy, geography, alliances, unrest."""
    countries = _countries(task)
    pops = _populations(task, init)
    lines = []
    for c in countries:
        traits = []
        traits.append('revisionist' if _true(task, init, 'revisionist', c)
                      else 'status-quo')
        if _true(task, init, 'major-power', c):
            traits.append('major power')
        bits = [' '.join(traits)]
        if _has_economy(task):
            bits.append(f'economy {_econ(task, init, c)}')
        neighbours = [d for d in countries if d != c
                      and _true(task, init, 'adjacent', c, d)]
        if neighbours:
            bits.append('borders ' + ' and '.join(pretty(d.name) for d in neighbours))
        allies = [d for d in countries if d != c
                  and _true(task, init, 'allied', c, d)]
        if allies:
            bits.append('allied with ' + ' and '.join(pretty(d.name) for d in allies))
        if c in pops and _true(task, init, 'discontent', pops[c], c):
            bits.append('its population is restive')
        lines.append(f'{pretty(c.name)} — ' + '; '.join(bits) + '.')
    # relations that do not start neutral, standing sanctions regimes
    # (grouped by target), and standing war footings
    standing = []
    for a, b in combinations(countries, 2):
        level = _level(task, init, a, b)
        if level != 'neutral':
            text = LEVEL_TEXT[level].format(a=pretty(a.name), b=pretty(b.name))
            if level in ('tense', 'hostile', 'in-conflict') and _true(task, init, 'talks', a, b):
                text += ', with channels open'
            standing.append(text)
    for tgt in countries:
        srcs = [s for s in countries if s != tgt
                and _true(task, init, 'sanctions', s, tgt)]
        if srcs:
            standing.append(f'{pretty(tgt.name)} is under sanctions from '
                            + ' and '.join(pretty(s.name) for s in srcs))
    armed = [c for c in countries if _true(task, init, 'mobilized', c)]
    if armed:
        standing.append(' and '.join(pretty(c.name) for c in armed)
                        + (' are' if len(armed) > 1 else ' is') + ' mobilized')
    if standing:
        lines.append('As the horizon opens: ' + '; '.join(standing) + '.')
    # lines may open with an article name ("the United States — ...")
    return ' '.join(l[0].upper() + l[1:] for l in lines)


def render_event(task, action_instance, before, after):
    name = action_instance.action.name
    args = list(action_instance.actual_parameters)
    params = [str(p) for p in args]
    text = TEMPLATES.get(name, name + '(' + ', '.join(params) + ')')
    text = text.format(*[pretty(p) for p in params])
    # state-aware touches, read off the simulation
    if name == 'deescalate' and _true(task, before, 'sanctions', args[0], args[1]):
        text += ', lifting its sanctions'
    if name == 'protest' and (_true(task, before, 'repressed', args[0], args[1])
                              or _true(task, before, 'reformed', args[1])):
        text = f'fresh protests erupt across {pretty(params[1])}'
    if name in ECON_EVENTS and _has_economy(task):
        moved = [c for c in _countries(task)
                 if _econ(task, before, c) != _econ(task, after, c)]
        if moved:
            text += ' (economy: ' + ', '.join(
                f'{pretty(c.name)} now {_econ(task, after, c)}' for c in moved) + ')'
    return _sentence(text)


def render_headline(task, plan, final, stratum):
    dyad = lambda a, b: f'{pretty(a.name)}–{pretty(b.name)}'
    pairs = lambda level: [(a, b) for a, b in combinations(_countries(task), 2)
                           if _level(task, final, a, b) == level]
    wars = [(str(ai.action.name), [str(p) for p in ai.actual_parameters])
            for ai in plan.actions if ai.action.name in ('attack', 'strike')]
    war_pairs = pairs('in-conflict')
    # war events whose dyad is still at war at horizon end; an inherited
    # standing war must not put a settled flare-up in the headline
    live = [w for w in wars
            if any({w[1][0], w[1][1]} == {a.name, b.name} for a, b in war_pairs)]

    if live:
        verb = {'attack': 'invades', 'strike': 'strikes'}[live[-1][0]]
        return f'War: {pretty(live[-1][1][0])} {verb} {pretty(live[-1][1][1])}'
    if wars:
        return 'A war flares and burns out'
    if war_pairs:
        label = 'The war endures' if stratum == 'frozen' else 'War'
        return f'{label}: ' + ', '.join(dyad(a, b) for a, b in war_pairs)
    if pairs('hostile'):
        armed = any(_true(task, final, 'mobilized', c) for c in _countries(task))
        label = 'Armed standoff' if armed else 'Standoff'
        return f'{label}: ' + ', '.join(dyad(a, b) for a, b in pairs('hostile'))
    if pairs('tense'):
        return 'Contained frictions: ' + ', '.join(dyad(a, b) for a, b in pairs('tense'))
    if pairs('cooperative'):
        return 'Quiet consolidation'
    return 'An uneventful horizon'


def render_landing(task, init, final):
    countries = _countries(task)
    pops = _populations(task, init)
    parts = []
    for a, b in combinations(countries, 2):
        level = _level(task, final, a, b)
        if level == 'neutral':
            if _level(task, init, a, b) != 'neutral':
                parts.append(f'{pretty(a.name)} and {pretty(b.name)} are back to normal relations')
            continue
        text = LEVEL_TEXT[level].format(a=pretty(a.name), b=pretty(b.name))
        if level in ('tense', 'hostile', 'in-conflict') and _true(task, final, 'talks', a, b):
            text += ', with channels open'
        parts.append(text)
    for a in countries:
        for b in countries:
            if a != b and _true(task, final, 'sanctions', a, b):
                parts.append(f"{pretty(a.name)}'s sanctions on {pretty(b.name)} are in force")
    armed = [c for c in countries if _true(task, final, 'mobilized', c)]
    if armed:
        parts.append(' and '.join(pretty(c.name) for c in armed)
                     + (' remain mobilized' if len(armed) > 1 else ' remains mobilized'))
    for c, p in pops.items():
        if _true(task, final, 'reformed', c):
            parts.append(f'{pretty(c.name)} has enacted reforms at home')
        if _true(task, final, 'repressed', p, c):
            parts.append(f"{pretty(c.name)}'s population lives under repression")
        if _true(task, final, 'protesting', p, c):
            parts.append(f'protests continue in {pretty(c.name)}')
    landing = _sentence('; '.join(parts)) if parts else 'The map is unchanged.'
    if _has_economy(task):
        landing += ' War chests: ' + ', '.join(
            f'{pretty(c.name)} {_econ(task, init, c)} → {_econ(task, final, c)}'
            for c in countries) + '.'
    return landing


def render_brief(task, plan, states, stratum):
    """(headline, narrative, landing) for one simulated scenario."""
    narrative = ' '.join(render_event(task, ai, states[t], states[t + 1])
                         for t, ai in enumerate(plan.actions))
    headline = render_headline(task, plan, states[-1], stratum)
    landing = render_landing(task, states[0], states[-1])
    return headline, narrative, landing
