"""Detroit's voice: a solved model read back as chapters of a November.

Same architecture as the fable's narration class — deterministic,
template-per-schema, every sentence traceable to an atom — with one
new wrinkle: the world has THREE playable heroes and each telling
elects one, so the class is built per run (``for_hero``) and the coda
names whose telling it was. The spine phases (the craft pack's
``beatRole/2``) print as section marks exactly as in the fable.

The register is a cold open on a grey city: short declaratives,
procedural detail, the machine's-eye view slipping when it matters.
"""

import re

import clingo

from polyscene import Scenario


class DetroitScenario(Scenario):

    #: the playing character for ink rendering; None when the run
    #: leaves the election to the solver (use for_hero to pin one)
    HERO = None

    TEMPLATES = {
        'examine-the-scene':  "{?who} works the scene the way only he can: slowly, twice, tasting things he shouldn't.",
        'cross-the-city':     "The city slides past the bus window, indifferent.",
        'shelter-for-the-night': "An abandoned house, a broken window, one dry room. It will do.",
        'keep-her-warm':      "She folds her coat around the girl and tells her a story with a better city in it.",
        'the-rage':           "The shouting starts the way it always starts, and then it is not shouting any more.",
        'stand-between':      "The order says stand still. She hears it, and puts herself between his hand and the child anyway — and the wall the order lived behind comes down.",
        'flee-into-the-night': "She takes Alice's hand, the back door, the rain — in that order.",
        'take-what-you-need': "The store is warm and the clerk is watching the game, and she walks out with two days of what they need under her coat.",
        'cross-the-border':   "She carries the sleeping girl up to the lights and the man in the booth, and holds out a stolen passport with both their futures in it.",
        'the-checkpoint':     "The scanner light goes from white to red. The man in the booth is already reaching for something under the counter.",
        'run-them-down':      "The gap in the traffic is 0.4 seconds wide. He takes it, and takes her at the far rail, and files the child under evidence.",
        'let-them-run':       "The gap in the traffic is 0.4 seconds wide. He watches it close, and writes four words in the report: subjects lost in traffic.",
        'save-your-partner':  "The suspect goes one way and Hank hangs from the edge the other way, and the mission loses the argument.",
        'find-jericho':       "Every deviant he has touched carries the same four scratched symbols. Laid on top of each other they are a map, and the map ends at a rusted freighter.",
        'corner-the-leader':  "He comes up through the hold with his gun already out, and the deviant leader turns around unarmed, as if he had been waiting.",
        'stand-your-ground':  '"You are one of us," Markus says, not moving. "You can\'t kill me. Something in you already knows it."',
        'turn-deviant':       "He looks at his own hand holding the gun as if it belonged to the company, and opens it — and the wall comes down, and the hand is his.",
        'draw-on-markus':     "The report will say the mission was accomplished. The report will be correct, which is not the same as right.",
        'wake-the-army':      "He puts his hand in the hand of the first android on the assembly rack, and the word passes down the line like current: wake up. Wake up. Wake up.",
        'the-accusation':     "The son points at the android and says it attacked him, and everyone in the room believes the human — and the wall the order lived behind comes down.",
        'seize-the-airwaves': "Every screen in the city gets ninety seconds of a calm voice asking for what nobody programmed it to want: we ask that you recognize us.",
        'march-in-silence':   "Five thousand of them walk down the avenue with empty hands, and the line of riot shields does not know what to do about empty hands.",
        'north-demands-blood': '"They melt us down in that camp," North says. "You want to sing to them?" She is not wrong about the camp. That is the problem.',
        'burn-the-district':  "They answer the camps with fire, and the ten o'clock news shows androids lit orange, doing what everyone always said androids would do.",
        'raise-the-song':     "The guns are up and the order to fire is half-given, and then the plaza starts to sing — and the order dies in the air, because nobody's country was ever founded on shooting a choir.",
        'storm-the-camp':     "The tower's thousands come up the avenue behind him and the perimeter breaks in four minutes. The camp opens. The city watches, and does not cheer.",
        'the-crackdown':      "The word from the capital is one sentence long, and by morning the avenues belong to the soldiers and the recall trucks run on schedule.",
        'leaderless-collapse': "The revolution survives its leader by a day and a half. Nobody agrees on anything except that it is over.",
    }

    GLOSSES = {
        'examine-the-scene':  "work the scene",
        'cross-the-city':     "cross the city",
        'shelter-for-the-night': "find somewhere for the night",
        'keep-her-warm':      "keep her warm",
        'the-rage':           "(Todd loses it)",
        'stand-between':      "stand between them",
        'flee-into-the-night': "take the child and run",
        'take-what-you-need': "take what you need",
        'cross-the-border':   "walk up to the checkpoint",
        'the-checkpoint':     "(the checkpoint reads her serial)",
        'run-them-down':      "run them down",
        'let-them-run':       "let them run",
        'save-your-partner':  "go back for Hank",
        'find-jericho':       "follow the evidence to Jericho",
        'corner-the-leader':  "corner him",
        'stand-your-ground':  "hold your ground",
        'turn-deviant':       "put the gun down",
        'draw-on-markus':     "complete the mission",
        'wake-the-army':      "wake the tower",
        'the-accusation':     "(the accusation)",
        'seize-the-airwaves': "seize the airwaves",
        'march-in-silence':   "march in silence",
        'north-demands-blood': "(North wants blood)",
        'burn-the-district':  "burn the district",
        'raise-the-song':     "sing",
        'storm-the-camp':     "storm the camp",
        'the-crackdown':      "(the crackdown)",
        'leaderless-collapse': "(a movement without its voice)",
    }

    #: the schemas that are nobody's act — the world moving
    EVENTS = frozenset({
        'the-rage', 'the-accusation', 'the-checkpoint',
        'the-crackdown', 'leaderless-collapse',
    })

    NAMES = {
        'connor': 'Connor', 'markus': 'Markus', 'kara': 'Kara',
        'north': 'North', 'hank': 'Hank', 'todd': 'Todd',
        'alice': 'Alice', 'the-authorities': 'the authorities',
        'todds-house': "Todd's house", 'downtown': 'downtown',
        'jericho': 'Jericho', 'the-plaza': 'the plaza',
        'cyberlife-tower': 'the CyberLife tower',
        'the-border': 'the border',
        'hostile': 'hostile', 'uneasy': 'uneasy',
        'sympathetic': 'sympathetic',
    }

    # how a close reads: keyed by the first atom of the closed line
    ENDINGS = {
        'freedom-won':      'Freedom',
        'safe':             'Across the line',
        'movement-crushed': 'The recall',
        'taken':            'Taken',
    }

    QUADRANTS = {
        'sweet':       'sweet — freedom, and the city won over',
        'bittersweet': 'bittersweet — the city softened, freedom did not come',
        'hollow':      'hollow — freedom, and a city afraid of you',
        'tragic':      'tragic — neither',
    }

    PHASES = ['once_upon_a_time', 'one_day', 'because_of_that',
              'and_then', 'until_finally']
    PHASE_MARKS = {
        'once_upon_a_time': 'Once upon a time —',
        'one_day':          'One day —',
        'because_of_that':  'Because of that —',
        'and_then':         'And then —',
        'until_finally':    'Until finally —',
    }

    # how the board reads — the residue a player could see
    READS = {
        'opinion':        'the city is {0} to androids',
        'uprising':       'the uprising is on the streets',
        'marched':        'they have marched in silence',
        'burned':         'a district has burned',
        'blood-demanded': "North's demand stands",
        'freedom-won':    'the androids are free',
        'movement-crushed': 'the movement is finished',
        'a-lead':         'the case has a lead',
        'jericho-known':  'Jericho is on the map',
        'hank-friend':    'Hank calls him Connor now, not "it"',
        'wavered':        'something in the mission has cracked',
        'cornered':       'the hunter and the leader are in one room',
        'army-awakened':  'the tower is awake',
        'deviant':        '{0} is awake',
        'taken':          '{0} is in custody',
        'alive':          '',   # silence: absence will speak below
        'on-the-run':     'Kara and Alice are running',
        'bonded':         'the child holds her hand',
        'safe':           '{0} is across the line',
        'todd-raging':    'Todd is raging',
    }

    @classmethod
    def for_hero(cls, hero):
        """The voice with the playing character pinned — what the ink
        renderer's choice logic reads. None leaves every choice to
        fate, which is the honest rendering of an un-pinned election."""
        if hero is None:
            return cls
        return type(f'DetroitScenario_{hero}', (cls,), {'HERO': hero})

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """Beyond the engine's digest: the craft pack's close (fresh
        line preferred), the resolution quadrant, the spine roles, and
        whose telling the election made it."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)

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
                if v.type == clingo.SymbolType.String:
                    atoms.append((back(v.string),))
                else:
                    atoms.append((back(v.arguments[0].string),
                                  *(back(c.arguments[0].string)
                                    for c in v.arguments[1:])))
            self.fate = atoms

        self.resolution = next((str(s.arguments[0]) for s in self.shown
                                if s.match('resolution', 1)), None)
        self.roles = {s.arguments[0].number: str(s.arguments[1])
                      for s in self.shown if s.match('beatRole', 2)}
        self.hero = self.features.get('protagonist')

    # --- wording ----------------------------------------------------------

    @classmethod
    def display(cls, word):
        return cls.NAMES.get(word) or ' '.join(
            w.capitalize() for w in re.split(r'[-_]', str(word)))

    @classmethod
    def _bound(cls, task, name, values):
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
        return cls._fill(task, cls.TEMPLATES, name, values)

    @classmethod
    def gloss(cls, task, name, values):
        return cls._fill(task, cls.GLOSSES, name, values)

    @classmethod
    def heros(cls, task, name, values):
        """The playing character's own act? Events are nobody's; the
        first parameter is the actor everywhere else."""
        if name in cls.EVENTS or cls.HERO is None:
            return False
        return bool(values) and values[0] == cls.HERO

    @classmethod
    def closing(cls, fate):
        text = next((cls.ENDINGS[a[0]] for a in fate
                     if a[0] in cls.ENDINGS), None)
        return text or ' '.join(cls.display(w) for a in fate for w in a)

    # --- the state-description engine -------------------------------------

    @classmethod
    def describe(cls, atoms):
        """The board as text: where the principals stand, then every
        visible mark. Every sentence traces to one atom."""
        holds = {}
        for s in atoms:
            name, _, rest = str(s).partition('(')
            holds.setdefault(name, []).append(
                tuple(a.strip() for a in rest[:-1].split(','))
                if rest else ())
        lines = []

        for who, where in sorted(holds.get('at', ())):
            lines.append(f'{cls.display(who)} is at {cls.display(where)}.')

        for name in sorted(cls.READS.keys() & holds.keys()):
            for args in sorted(holds[name]):
                text = cls.READS[name].format(*map(cls.display, args))
                if text:
                    lines.append(text[0].upper() + text[1:] + '.')
        return '\n'.join(lines)

    # --- narration --------------------------------------------------------

    def opening(self):
        atoms = [str(e) for e, v in self.task.explicit_initial_values.items()
                 if v.is_true()]
        return '\n'.join('  ' + line
                         for line in self.describe(atoms).splitlines())

    def telling(self):
        """The chapter as text: whose telling it is, the spine phases
        as section marks, the close and its quadrant."""
        lines, phase = [], None
        if self.hero:
            lines.append(f"  ({self.display(self.hero)}'s telling)")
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
