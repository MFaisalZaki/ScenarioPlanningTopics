"""The fable's voice: a solved model read back as a Pixar-shaped short.

``FableScenario`` is the narration class — every word the pipeline
speaks about this world lives here, keyed by the world's own names:
one passage per schema (``TEMPLATES``), one choice label
(``GLOSSES``), display spellings (``NAMES``), how a close reads
(``ENDINGS``), and how a board reads (``WHERE``, ``READS``). Same
architecture as winedark's narration class, same deterministic
template-per-fluent contract: every sentence traces to one atom.

What is new is the SPINE: the craft pack shows ``beatRole/2`` — which
phase of Kenn Adams' story spine each beat plays — and ``telling()``
prints those phases as the section marks they are, so a telling reads

    Once upon a time —
      1. She runs her practice turn ...
    One day —
      3. Sleek posts the regatta notice ...
    Because of that —
      ...
    Until finally —
      8. She puts the line on Barnacle ...
      — Wanted here (bittersweet)

The register is a storybook read aloud: plain, warm, a little dry.
"""

import re

import clingo

from polyscene import Scenario


class FableScenario(Scenario):

    #: the playing character: a choice belongs to the player only when
    #: Scrap acts it — anyone else's beat is the world's
    HERO = 'scrap'

    # one passage per schema; {?param} is the parameter's display name
    TEMPLATES = {
        'practice-turn':   "She runs her practice turn between the moorings, neat as a stitch.",
        'mend-the-mooring': "She noses along {?whose}'s mooring and makes the worn line fast. It is not anybody's job. That is rather the point.",
        'steam':           "She takes the channel for {?to}, the way you are supposed to take it.",
        'challenge-the-harbour': "{?who} posts the regatta notice where every boat in the harbour will read it.",
        'taunt':           '"A tug," {?who} says, to nobody in particular, "is furniture that smokes."',
        'boast':           "She says she has pulled bigger boats than {?at} off the sands, which is true, and loudly.",
        'enter-the-race':  "She puts her name on the list. The harbour reads it twice.",
        'shave-the-sands': "She cuts across the sands at low water with her engine screaming, because people are watching.",
        'round-the-point': "She rounds the point with the fleet behind her, which has never happened to anyone's knowledge.",
        'the-norther-rises': "The norther comes down the coast with no appointment and no manners.",
        'the-ferry-founders': "{?whom} takes a sea over the bow and stops answering his own engine.",
        'tow-him-in':      "She puts the line on {?whom} and pulls for home with the whole sea against her.",
        'stand-on':        "She looks at {?whom} once and puts her bow back on the line.",
        'take-the-cup':    "They give her the cup on the harbour steps, and she is very gracious about it, for a tug.",
        'the-sands-take-you': "The hot engine dies where the water is thinnest, and the tide sets her on the sands.",
        'the-tide-lifts-you': "The tide comes back and lifts her off, free, for no reason at all.",
        'pull-him-free':   "{?who} comes out into the weather and pulls her off the way she once made his line fast: without being asked.",
        'the-norther-breaks-you': "The norther finds the hot engine and the thin water at the same time, and that is that.",
    }

    # the choice labels; a parenthesised label is the world's beat, not
    # an offer — the player never picks it, fate does
    GLOSSES = {
        'practice-turn':   "run your turn",
        'mend-the-mooring': "see to his mooring",
        'steam':           "take the channel",
        'challenge-the-harbour': "(the notice goes up)",
        'taunt':           "(Sleek has opinions)",
        'boast':           "say the thing back",
        'enter-the-race':  "enter the race",
        'shave-the-sands': "shave the sands",
        'round-the-point': "round the point",
        'the-norther-rises': "(the glass falls)",
        'the-ferry-founders': "(the old ferry founders)",
        'tow-him-in':      "take the tow",
        'stand-on':        "hold your course",
        'take-the-cup':    "take the cup",
        'the-sands-take-you': "(the sands take her)",
        'the-tide-lifts-you': "(the tide is kind)",
        'pull-him-free':   "(Barnacle remembers his mooring)",
        'the-norther-breaks-you': "(the norther finishes it)",
    }

    #: the schemas that are nobody's act at all — the world moving
    EVENTS = frozenset({
        'the-norther-rises', 'the-ferry-founders', 'the-sands-take-you',
        'the-tide-lifts-you', 'the-norther-breaks-you',
        'challenge-the-harbour', 'taunt',
    })

    # how a name is set in prose
    NAMES = {
        'scrap': 'Scrap', 'barnacle': 'Barnacle', 'sleek': 'Sleek',
        'the-norther': 'the norther', 'the-tide': 'the tide',
        'harbour': 'the harbour', 'open-water': 'the open water',
    }

    # how a close reads: keyed by the first atom of the closed line
    ENDINGS = {
        'cup-won': 'The cup',
        'trusted': 'Wanted here',
        'wrecked': 'On the sands',
    }

    # how the resolution quadrant reads beside it
    QUADRANTS = {
        'sweet':       'sweet — the cup and the harbour both',
        'bittersweet': 'bittersweet — the need won, the want let go',
        'hollow':      'hollow — the cup, and nothing it was for',
        'tragic':      'tragic — neither',
    }

    # the spine phases, in reading order, and how each is set
    PHASES = ['once_upon_a_time', 'one_day', 'because_of_that',
              'and_then', 'until_finally']
    PHASE_MARKS = {
        'once_upon_a_time': 'Once upon a time —',
        'one_day':          'One day —',
        'because_of_that':  'Because of that —',
        'and_then':         'And then —',
        'until_finally':    'Until finally —',
    }

    # how a place reads when the player stands in it
    WHERE = {
        'harbour':    'Moorings, diesel, gulls with opinions.',
        'open-water': 'The weather owns everything past the point.',
    }

    # how a mark on the world reads — the residue the player can see
    READS = {
        'regatta-on':   'the regatta notice is up',
        'entered':      'your name is on the list',
        'rounded':      'you have rounded the point',
        'race-lost':    'the race has gone on without you',
        'cup-won':      'the cup is yours',
        'trusted':      'the harbour knows what you are worth',
        'storm':        'the norther is on the coast',
        'engine-hot':   'your engine is running hot',
        'aground':      'you are on the sands',
        'wrecked':      'you are finished',
        'foundering':   '{0} is foundering',
        'favour':       '{0} owes you one',
        'stung':        "Sleek's words are still in the water",
        'talked-about': 'the harbour is talking about you',
        'passed-him-by': 'you left him out there',
    }

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """The engine's digest comes from super(); read here is the
        craft pack's own: `fate` (the terminal line the telling closed
        on, off endingClosed/2), `resolution` (the want/need quadrant),
        and `roles` (the spine phase of each beat, off beatRole/2)."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)

        # a close can satisfy several lines at once; the one the
        # closing beat itself completed (freshClose) is the story's own
        fresh = {str(s.arguments[0]) for s in self.shown
                 if s.match('freshClose', 2)}
        closed = [s for s in self.shown if s.match('endingClosed', 2)]
        shown = next((s for s in closed if str(s.arguments[0]) in fresh),
                     next(iter(closed), None))
        self.fate = None
        if shown is not None:
            back = lambda s: s.replace('_', '-')
            atoms = []
            for var in shown.arguments[0].arguments:
                v = var.arguments[0]
                if v.type == clingo.SymbolType.String:   # nullary fluent
                    atoms.append((back(v.string),))
                else:   # variable((name, constant(arg)...))
                    atoms.append((back(v.arguments[0].string),
                                  *(back(c.arguments[0].string)
                                    for c in v.arguments[1:])))
            self.fate = atoms

        self.resolution = next((str(s.arguments[0]) for s in self.shown
                                if s.match('resolution', 1)), None)
        self.roles = {s.arguments[0].number: str(s.arguments[1])
                      for s in self.shown if s.match('beatRole', 2)}

    # --- wording ----------------------------------------------------------

    @classmethod
    def display(cls, word):
        """A world name in prose: its NAMES entry, or itself
        capitalized."""
        return cls.NAMES.get(word) or ' '.join(
            w.capitalize() for w in re.split(r'[-_]', str(word)))

    @classmethod
    def _bound(cls, task, name, values):
        """{parameter name: value word} for one beat."""
        return dict(zip((p.name for p in task.action(name).parameters),
                        values))

    @classmethod
    def _fill(cls, task, table, name, values):
        text = table.get(name)
        if text is None:
            return ' '.join(cls.display(w) for w in (name, *values))
        bound = cls._bound(task, name, values)
        return re.sub(r'\{\?([\w-]+)\}',
                      lambda m: cls.display(bound.get(m.group(1), '?')),
                      text)

    @classmethod
    def tell(cls, task, name, values):
        """One beat's passage."""
        return cls._fill(task, cls.TEMPLATES, name, values)

    @classmethod
    def gloss(cls, task, name, values):
        """One beat's choice label."""
        return cls._fill(task, cls.GLOSSES, name, values)

    @classmethod
    def heros(cls, task, name, values):
        """Is this beat the playing character's own act? An event is
        nobody's; otherwise the first parameter serves."""
        if name in cls.EVENTS:
            return False
        return bool(values) and values[0] == cls.HERO

    @classmethod
    def closing(cls, fate):
        """How the terminal line a telling closed on reads."""
        text = next((cls.ENDINGS[a[0]] for a in fate
                     if a[0] in cls.ENDINGS), None)
        return text or ' '.join(cls.display(w) for a in fate for w in a)

    # --- the state-description engine -------------------------------------

    @classmethod
    def describe(cls, atoms):
        """A state as the player's context. `atoms` is any iterable of
        TRUE ground atoms as strings — a weave board or an initial
        state alike. Every sentence traces to one atom."""
        holds = {}
        for s in atoms:
            name, _, rest = str(s).partition('(')
            holds.setdefault(name, []).append(
                tuple(a.strip() for a in rest[:-1].split(','))
                if rest else ())
        lines = []

        place = next((a[1] for a in holds.get('at', ())
                      if a[0] == cls.HERO), None)
        if place:
            head = cls.display(place)
            lines.append(head[0].upper() + head[1:] + '.'
                         + (' ' + cls.WHERE[place]
                            if place in cls.WHERE else ''))

        for name in sorted(cls.READS.keys() & holds.keys()):
            for args in sorted(holds[name]):
                text = cls.READS[name].format(*map(cls.display, args))
                lines.append(text[0].upper() + text[1:] + '.')
        return '\n'.join(lines)

    # --- narration --------------------------------------------------------

    def opening(self):
        """The board the story starts from — instance-level, so a run
        states it once."""
        atoms = [str(e) for e, v in self.task.explicit_initial_values.items()
                 if v.is_true()]
        return '\n'.join('  ' + line
                         for line in self.describe(atoms).splitlines())

    def telling(self):
        """The story as text: the spine phases as section marks, one
        passage per beat, closing on how its own line reads and which
        quadrant it sits in."""
        lines, phase = [], None
        for i, ai in enumerate(self.plan.actions, 1):
            role = self.roles.get(i)
            if role is not None and role != phase:
                lines.append('  ' + self.PHASE_MARKS.get(role, ''))
                phase = role
            lines.append(f'  {i:>2}. ' + self.tell(
                self.task, ai.action.name,
                [str(p) for p in ai.actual_parameters]))
        if self.fate:
            coda = self.closing(self.fate)
            if self.resolution in self.QUADRANTS:
                coda += f'  ({self.QUADRANTS[self.resolution]})'
            lines.append('      — ' + coda)
        return '\n'.join(lines)
