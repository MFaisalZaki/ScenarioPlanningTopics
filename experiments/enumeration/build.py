"""Build the exhaustive-enumeration program: every admissible cameo
scenario from the 2025-12-01 board, horizon 10, projected onto who the
focal country warred with and who newly allied with it.

The board is assembled from the cameo grounder's own validity-dated
curated tables, filtered to the as-of date -- alliances, standing
sanctions, trade partnerships, dependence, adjacency, strike reach,
revisionism, and the economy ladder all come from GdeltGrounder's
editorial data, exactly as a GDELT-grounded run would carry them. The
one layer the event record normally supplies -- where each pair stands
on the security ladder -- is stated by hand below (RUNGS), era-correct
and editorial like the tables themselves. No event record is supplied
at all: the record-gated focal election then nominates every country
and elects exactly one per scenario (the solver picks), the antagonist
and supporter elections stay silent, and the frequency family prices
every class from a flat base rate plus the domain's own severity table.

    venv/bin/python experiments/enumeration/build.py   # -> all-scenarios.lp
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'examples'))

from unified_planning.io import PDDLReader           # noqa: E402
from unified_planning.model import Object            # noqa: E402

from polyscene import ScenarioEngine, Topic          # noqa: E402
from cameo.grounder import GdeltGrounder             # noqa: E402
from cameo.tables import OBSERVABLE, LADDER_LEVEL, SEVERITY  # noqa: E402

AS_OF = '2025-12-01'
CAST = ['USA', 'GBR', 'ISR', 'RUS', 'CHN', 'IRN']
HORIZON = 10

#: the frequency family's base rate with no record to price from: every
#: root at the same weight, so a beat pays FLAT_ROOT_RATE plus its
#: class's severity -- the relative pricing of the severity table with
#: an uninformed prior underneath
FLAT_ROOT_RATE = 2

#: the security-ladder verdicts the event record normally supplies,
#: stated era-correct for 2025-12-01 (symmetric; every unlisted pair of
#: the cast opens neutral): Israel and Iran hostile under the June-2025
#: ceasefire, Washington hostile with Tehran since its part in that
#: war, London and Moscow at the sharpest western rung, Washington
#: tense with Moscow (sanctions standing, talks live) and with Beijing
#: (trade war under an October truce), London tense with Tehran under
#: the snapback-era sanctions
RUNGS = {
    ('ISR', 'IRN'): 'hostile',
    ('USA', 'IRN'): 'hostile',
    ('GBR', 'RUS'): 'hostile',
    ('USA', 'RUS'): 'tense',
    ('USA', 'CHN'): 'tense',
    ('GBR', 'IRN'): 'tense',
}


class EnumerationTopic(Topic):
    """The cameo world on a hand-stated 2025-12-01 board, with the
    experiment overlay (enumeration.lp) on top of the cameo topic's own
    rules -- the engine, the domain and geopolitics.lp run unmodified."""

    name = 'cameo-enumeration'
    domain = os.path.join(ROOT, 'examples', 'cameo', 'domain.pddl')
    encodings = [os.path.join(ROOT, 'examples', 'cameo', 'geopolitics.lp'),
                 os.path.join(HERE, 'enumeration.lp')]

    def __init__(self):
        super().__init__(spread=())
        self.g = GdeltGrounder(CAST, as_of=AS_OF)

    # --- the instance ---------------------------------------------------

    def ground(self):
        g = self.g
        cast = set(g.countries)

        # the doctrine constants inlined, exactly as the grounder does
        text = open(self.domain).read()
        for name, v in g.DOCTRINE.items():
            text = re.sub(r'^\s*\(%s\)\s*(?:;.*)?\n' % re.escape(name),
                          '', text, flags=re.M)
            text = text.replace(f'({name})', str(v))

        task = PDDLReader().parse_problem_string(text, None)
        task.name = f'cameo-enumeration-{AS_OF}'
        ct, gt = task.user_type('country'), task.user_type('group')
        cs = {c: Object(g.pddl_name(c), ct) for c in g.countries}
        ps = {c: Object(g.pddl_name(c) + '-pop', gt) for c in g.countries}
        task.add_objects(list(cs.values()) + list(ps.values()))

        def hold(fluent, *args):
            task.set_initial_value(task.fluent(fluent)(*args), True)

        for c in g.countries:
            hold('population-of', ps[c], cs[c])

        # traits and standing relations, from the era-filtered curated
        # tables (g.<TABLE> is the as-of view)
        for c in g.MAJOR_POWERS & cast:
            hold('major-power', cs[c])
        for c in (g.MAJOR_POWERS | g.STRIKE_REACH) & cast:
            hold('strike-reach', cs[c])
        for c in g.REVISIONIST & cast:
            hold('revisionist', cs[c])
        for pair in g.ADJACENT:
            if pair <= cast:
                a, b = sorted(pair)
                hold('adjacent', cs[a], cs[b]); hold('adjacent', cs[b], cs[a])
        for pair in g.ALLIED:
            if frozenset(pair) <= cast:
                a, b = sorted(pair)
                hold('allied', cs[a], cs[b]); hold('allied', cs[b], cs[a])
        for pair in g.TRADE_PARTNERS:
            if pair <= cast:
                a, b = sorted(pair)
                hold('partners', cs[a], cs[b]); hold('partners', cs[b], cs[a])
        for s, t in g.SANCTIONS:
            if s in cast and t in cast:
                hold('sanctions', cs[s], cs[t])
        for d, p in g.DEPENDENT:
            if d in cast and p in cast:
                hold('dependent', cs[d], cs[p])

        # the security ladder: the record's verdict layer, hand-stated
        rung_of = {}
        for (a, b), rung in RUNGS.items():
            rung_of[frozenset((a, b))] = rung
        for i, a in enumerate(g.countries):
            for b in g.countries[i + 1:]:
                rung = rung_of.get(frozenset((a, b)), 'neutral')
                hold(rung, cs[a], cs[b]); hold(rung, cs[b], cs[a])

        # the economy ladder, from the grounder's own GDP/milex blend
        for c in g.countries:
            task.set_initial_value(task.fluent('economy')(cs[c]),
                                   g.economy(c))
        return task

    # --- the observed record: none ---------------------------------------

    def facts(self, task):
        """The static domain tables only -- the news-feed schema, the
        escalation ladder, the severity table -- plus the flat base
        rate. No observed/4, no focalCountry, no antagonistCountry, no
        driftRate: the record-gated machinery degrades to the free
        election and the silent gates the experiment wants."""
        lines = [f'observable(@q("{base}"), "{root}", @q("{kind}")).'
                 for base, (root, kind) in sorted(OBSERVABLE.items())]
        lines += [f'escalationLevel(@q("{n}"), {l}).'
                  for n, l in sorted(LADDER_LEVEL.items())]
        lines += [f'severity(@q("{n}"), {d}).'
                  for n, d in sorted(SEVERITY.items())]
        roots = sorted({root for root, _ in OBSERVABLE.values()})
        lines += [f'rootRate("{root}", {FLAT_ROOT_RATE}).' for root in roots]
        return '\n'.join(lines)


def main():
    engine = ScenarioEngine(EnumerationTopic(), horizon=HORIZON)
    out = os.path.join(HERE, 'all-scenarios.lp')
    with open(out, 'w') as f:
        f.write(engine.lp_program)
    print(out)


if __name__ == '__main__':
    main()
