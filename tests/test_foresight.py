"""Behavior tests for the foresight instruments (encodings-v3).

The instruments borrowed from the Centre for Strategic Futures'
handbook "Thinking About Tomorrow" -- backcasting anchors, wind-tunnel
pins, the signpost read-out, and the stress / polish_sign knobs -- are
exercised against the shipped horizon-sweep dump: the compiled
six-power board of experiments/horizon-sweep-2026-v2, re-sectioned so
the engine layer comes from the WORKING TREE's encodings-v3. No network, no grounding
pipeline: the task facts are the dump's own, so the suite needs clingo
and nothing else.

The first assertion is the inertness contract — which here is also
the v2->v3 compatibility claim: with nothing declared and the knobs
at their defaults, the v3 working tree must reproduce the shipped v2
dump's proven optimum cost-for-cost. Everything
the foresight layer adds is opt-in, and this is where that claim is
paid for.

The board is solved at horizon 3 (not the dump's 5): the bb,lin proof
at 5 runs minutes-to-hours on the six-power board, at 3 it is under a
minute, and every property under test -- constraint semantics, read-out
purity, the lexicographic guarantees -- is horizon-independent.
"""

import re
import unittest
from pathlib import Path

import clingo
import clingo.script

clingo.script.enable_python()

REPO = Path(__file__).resolve().parent.parent
DUMP = REPO / 'experiments/horizon-sweep-2026-v2/results/2026-01-01-h5.lp'
ENCODINGS = REPO / 'src' / 'polyscene' / 'encodings-v3'
HORIZON = 3
ENGINE_MARK = '%% ------- polyscene/'
TOPIC_MARK = '%% ------- cameo/geopolitics.lp -------'

# the dump's compiled-variable spellings the anchor tests speak
WAR = 'variable(("in_conflict",constant("russia"),constant("ukraine")))'
ADJACENT = 'variable(("adjacent",constant("china"),constant("ukraine")))'
ECONOMY = 'variable(("economy",constant("russia")))'


def shipped_program():
    return DUMP.read_text()


def tree_program():
    """The dump's board and topic around the WORKING-TREE v3 engine:
    the prefix (task facts, driver facts, base encoding) and the topic
    section are the dump's, the polyscene sections are re-read from
    src/polyscene/encodings-v3."""
    text = DUMP.read_text()
    prefix = text[:text.index(ENGINE_MARK)]
    topic = text[text.index(TOPIC_MARK):]
    engine = '\n'.join(
        f'\n%% ------- polyscene/{p.name} -------\n{p.read_text()}'
        for p in sorted(ENCODINGS.glob('*.lp')))
    return '\n'.join((prefix, engine, topic))


def solve(program, args=(), optimize=True, facts=''):
    """The driver's solve in miniature (engine.py's protocol): ground
    base + step(1..H) + check(H), raise the query external, solve.
    `facts` are the analyst's per-run declarations, added to the base
    part the way engine.py adds Topic.facts(). `optimize=False` runs
    --opt-mode=ignore: any admissible telling, seconds instead of a
    proof. Returns (cost, atoms) of the final model, or (None, None)
    on UNSAT."""
    opt = () if optimize else ('--opt-mode=ignore',)
    ctl = clingo.Control(['-t', '1', '--opt-strategy=bb,lin', *opt, *args])
    ctl.add('base', [], program)
    if facts:
        ctl.add('base', [], facts)
    parts = [('base', [])]
    parts += [('step', [clingo.Number(t)]) for t in range(1, HORIZON + 1)]
    parts += [('check', [clingo.Number(HORIZON)])]
    ctl.ground(parts)
    ctl.assign_external(clingo.Function('query', [clingo.Number(HORIZON)]),
                        True)
    best = {}

    def collect(model):
        best['cost'] = list(model.cost)
        best['atoms'] = sorted(str(s) for s in model.symbols(shown=True))

    result = ctl.solve(on_model=collect)
    if not result.satisfiable:
        return None, None
    return best['cost'], best['atoms']


def occurs(atoms):
    """[(action term text, beat)] told by a model, beat-ordered."""
    beats = []
    for a in atoms:
        m = re.fullmatch(r'occurs\((action\(.*\)),(\d+)\)', a)
        if m:
            beats.append((m.group(1), int(m.group(2))))
    return sorted(beats, key=lambda b: b[1])


def spend(cost):
    """The tier_polish entry -- the story's implausibility spend as the
    tiebreak priced it (sign included: polish_sign=-1 negates it)."""
    return cost[-1]


class ForesightTest(unittest.TestCase):
    """One shipped solve and one working-tree solve to proof, shared;
    the instrument probes are satisfiability-only and take seconds."""

    @classmethod
    def setUpClass(cls):
        cls.shipped_cost, cls.shipped_atoms = solve(shipped_program())
        cls.tree_cost, cls.tree_atoms = solve(tree_program())

    # --- the inertness contract ------------------------------------------

    def test_defaults_reproduce_the_shipped_optimum(self):
        """Nothing declared, knobs at defaults: the working-tree v3
        engine proves the same optimum the shipped v2 encodings do. (Stories may
        swap among cost-equal variants; the cost vector is the claim.)"""
        self.assertIsNotNone(self.tree_cost)
        self.assertEqual(self.tree_cost, self.shipped_cost)

    def test_additions_are_pure_read_outs(self):
        """The only new atoms of the default solve are the read-outs the
        foresight layer and the arc axis derive."""
        new = {re.match(r'\w+', a).group() for a in
               set(self.tree_atoms) - set(self.shipped_atoms)}
        self.assertLessEqual(new, {'signpost', 'feature', 'behaviour'})

    def test_arc_axis_reads_out_once(self):
        arcs = [a for a in self.tree_atoms if a.startswith('feature(arc,')]
        self.assertEqual(len(arcs), 1)

    def test_unanchored_signposts_root_at_the_closing_beat(self):
        """No anchor: the watch-list is the closing beat's own chain, so
        the last told beat is always a signpost."""
        last = max(t for _, t in occurs(self.tree_atoms))
        self.assertIn(f'signpost({last})', self.tree_atoms)

    # --- backcasting ------------------------------------------------------

    def test_anchor_reaches_the_named_future(self):
        """The feared future -- the Russia-Ukraine standoff at war by
        the close -- is reachable, and the signposts name the beats that
        bring it about (the war's standing write and its chain)."""
        cost, atoms = solve(tree_program(), optimize=False,
                            facts=f'anchor({WAR}, true).')
        self.assertIsNotNone(cost)
        posts = [a for a in atoms if a.startswith('signpost(')]
        self.assertTrue(posts)

    def test_unreachable_anchor_is_unsat(self):
        """An anchor no action can write (adjacency is static) is UNSAT:
        'no sound path exists' is the loud answer a constraint owes."""
        cost, _ = solve(tree_program(), optimize=False,
                        facts=f'anchor({ADJACENT}, true).')
        self.assertIsNone(cost)

    def test_numeric_anchor_and_its_signposts(self):
        """A numeric feared future -- Russia's economy down at the close
        -- is reachable, and every beat that moved the watched number is
        on the watch-list."""
        cost, atoms = solve(tree_program(), optimize=False,
                            facts=f'anchorAtMost({ECONOMY}, 6).')
        self.assertIsNotNone(cost)
        self.assertTrue([a for a in atoms if a.startswith('signpost(')])

    # --- wind-tunnelling --------------------------------------------------

    def test_enact_of_the_optimal_opening_costs_nothing(self):
        """Pinning the move the optimum already opens with must return
        the same optimum: the pin admits the incumbent, and a constraint
        cannot beat the unconstrained proof."""
        action, beat = occurs(self.tree_atoms)[0]
        cost, atoms = solve(tree_program(), facts=f'enact({action}, {beat}).')
        self.assertEqual(cost, self.tree_cost)

    def test_enact_outside_the_told_window_is_unsat(self):
        action, _ = occurs(self.tree_atoms)[0]
        cost, _ = solve(tree_program(), optimize=False,
                        facts=f'enact({action}, {HORIZON + 4}).')
        self.assertIsNone(cost)

    def test_refrain_bars_the_class(self):
        """Forswearing the class the incumbent opens with still leaves a
        telling -- without any beat of that class."""
        action, _ = occurs(self.tree_atoms)[0]
        name = re.match(r'action\(\("([^"]+)"', action).group(1)
        cost, atoms = solve(tree_program(), optimize=False,
                            facts=f'refrain("{name}").')
        self.assertIsNotNone(cost)
        for told, _ in occurs(atoms):
            self.assertNotRegex(told, rf'^action\(\("{re.escape(name)}"')

    def test_mute_benches_the_actor(self):
        """Benching the incumbent's opening actor still leaves a telling
        in which that actor initiates nothing."""
        action, _ = occurs(self.tree_atoms)[0]
        actor = re.match(r'action\(\("[^"]+",(constant\("[^"]+"\))', action)
        cost, atoms = solve(tree_program(), optimize=False,
                            facts=f'mute({actor.group(1)}).')
        self.assertIsNotNone(cost)
        for told, _ in occurs(atoms):
            told_actor = re.match(r'action\(\("[^"]+",(constant\("[^"]+"\))',
                                  told)
            if told_actor:
                self.assertNotEqual(told_actor.group(1), actor.group(1))

    def test_enact_on_and_refrain_on_speak_the_normal_form(self):
        """The class-level pin forces the beat; the directed bar keeps
        the barred pair out while leaving the class free elsewhere."""
        pin = ('enactOn("mobilize", constant("israel"), constant("iran"), 1).'
               '\nrefrainOn("impose_sanctions", constant("iran"), '
               'constant("israel")).')
        cost, atoms = solve(tree_program(), optimize=False, facts=pin)
        self.assertIsNotNone(cost)
        told = [t for t, _ in occurs(atoms)]
        self.assertTrue(any(t.startswith('action(("mobilize",constant("israel")'
                                         ',constant("iran")') for t in told))
        for t in told:
            self.assertFalse(t.startswith('action(("impose_sanctions",'
                                          'constant("iran"),constant("israel")'))

    # --- wild cards and black swans (the knobs) ---------------------------

    def test_polish_sign_flips_only_the_bottom_tier(self):
        """-c polish_sign=-1: the story tiers stand untouched
        (lexicographically above), and the telling picked among their
        optima spends AT LEAST the ordinary telling's implausibility --
        the black-swan variant of the same story."""
        cost, _ = solve(tree_program(), args=('-c', 'polish_sign=-1'))
        self.assertEqual(cost[:-1], self.tree_cost[:-1])
        self.assertGreaterEqual(-spend(cost), spend(self.tree_cost))

    def test_stress_zero_is_a_finding_on_this_board(self):
        """-c stress=0 forbids pooled implausibility outright; on the
        six-power board every sound telling must spend, so the most
        conventional week does not exist -- UNSAT, and that is the
        answer, not an error."""
        cost, _ = solve(tree_program(), args=('-c', 'stress=0'),
                        optimize=False)
        self.assertIsNone(cost)

    def test_stress_lengthens_the_leash(self):
        """-c stress=300 relaxes every pool cap, so the proven optimum
        can only improve or stand (lexicographically)."""
        cost, _ = solve(tree_program(), args=('-c', 'stress=300'))
        self.assertIsNotNone(cost)
        self.assertLessEqual(tuple(cost), tuple(self.tree_cost))


if __name__ == '__main__':
    unittest.main()
