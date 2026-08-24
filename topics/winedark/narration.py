"""The Wine-Dark topic's voice: a solved model read back as story prose.

`WineDarkScenario` is the narration class — every word the pipeline
speaks about this world lives here, keyed by the world's own names:
one passage per schema (`TEMPLATES`), one choice label (`GLOSSES`),
the display spellings (`NAMES`), how a terminal line reads
(`ENDINGS`), and how a board reads (`WHERE`, `READS`, `CREW`).

It is also the STATE-DESCRIPTION ENGINE: `describe(atoms)` takes a
state — any iterable of true ground atoms as strings, a simulator
board or an initial state alike — and returns the player's context
for it. Deterministic and template-per-fluent on purpose: in a
deduction game the player reasons FROM the description, so every
sentence must trace to one state atom and an invented detail is a
false clue. A generative model can sit behind the same one-line
contract later (state in, prose out), but at authoring time — writing
more templates — never at run time.

The engine's half of the digest — cost, charges, the behaviour
fingerprint, `occurs` — is inherited from `polyscene.Scenario`; this
class adds what only the Odyssey knows, plus the topic's own read of
the model: `fate`, the terminal conjunction the telling closed on
(winedark.lp shows fateClosed/2).

The register is Emily Wilson's, not Alexander Pope's: plain, fast,
contemporary English. Never archaic.
"""

import re

import clingo

from polyscene import Scenario


class WineDarkScenario(Scenario):

    #: the playing character: a choice belongs to the player only when
    #: the hero acts it — anyone else's beat is the world's
    HERO = 'odysseus'

    # one passage per schema; {?param} is the parameter's display name
    TEMPLATES = {
        'propose-the-horse':  "{?who} puts the idea to them: a horse, hollow, left on the sand.",
        'storm-the-walls':    "They go at the walls in the open, and the walls take their price.",
        'enter-the-horse':    "They climb in and wait in the dark.",
        'open-the-horse':     "The bolt goes back, and they come down the rope one at a time.",
        'sack-the-city':      "They take the city apart. It takes all night and most of the morning.",
        'spare-the-temple':   "{?who} puts a guard on the temple door and keeps him there.",
        'violate-the-temple': "Something happens in the temple that nobody will admit to.",
        'raise-a-grave':      "They pile the stones and put his oar upright in them.",
        'claim-the-armour':   "{?who} argues for the armour, and wins the argument.",
        'ajax-falls-on-his-sword': "They find him at first light in a pen of slaughtered sheep, the sword set in the ground at the hilt.",
        'sacrifice-to':       "A thigh-bone wrapped in fat, and the smoke goes the right way.",
        'sail-on':            "They put out from {?from} and the coast goes down behind them.",
        'raid-the-town':      "They take the town in an hour and will not leave for three days.",
        'withdraw-at-once':   "{?who} counts them onto the ship while there is still light.",
        'taste-the-lotus':    "The people here are friendly and give them something to eat, and after that {?whom} does not want to leave.",
        'drag-them-back':     "They are weeping when he ties them under the benches.",
        'enter-the-cave':     "There is cheese in baskets and no one at home. {?who} waits to see who owns it.",
        'take-the-cheese':    "They load what they can carry and are back at the oars by dusk.",
        'blind-the-cyclops':  "The stake goes in hissing. The sound he makes brings the whole island to the mouth of the cave.",
        'escape-the-cave':    "They go out under the rams' bellies, one man to a fleece, and he counts the backs of his own flock as they pass.",
        'give-a-false-name':  '"Nobody," {?who} says, and lets him have it.',
        'shout-your-name':    "{?who} cannot leave it. He shouts his name across the water, and his father's name, and the name of the island he is from.",
        'lay-the-curse':      "Somewhere behind them, someone is talking to the sea.",
        'take-the-bag':       "The king gives him an ox-hide bag, tied with silver wire, and tells him not to open it.",
        'keep-watch':         "Nine days at the tiller. On the tenth, Ithaca is a smudge on the water and {?who} is still awake.",
        'open-the-bag':       "They are certain it is gold. They cut the wire while he sleeps.",
        'moor-inside':        "Deep water, high cliffs, a mouth like a gate. Every ship goes in but his.",
        'moor-outside':       "{?who} ties up outside the harbour mouth, the way a man does who has stopped trusting good anchorages.",
        'drink-the-cup':      "{?whom} drinks first, and stops being able to answer.",
        'take-the-herb':      "Black root, white flower. Hard for mortals to dig up; not for the one who hands it over.",
        'free-the-crew':      "She swears the great oath, and the bristles go back into their skin.",
        'stay-the-year':      "A year goes by the way a year does when nobody is counting it.",
        'fall-from-the-roof': "{?whom} sleeps on the roof for the cool of it, forgets the ladder, and breaks his neck in the yard.",
        'go-down-to-the-dead': "A trench, black blood, and a queue of people who used to be alive.",
        'question-the-shade': "{?whom} drinks, and remembers who he is, and answers.",
        'hear-the-prophecy':  "Leave the cattle alone, he says. Leave them alone and you may all get home. Touch them and you come home late, alone, on someone else's ship.",
        'come-back-from-the-dead': "He goes back up the same way, and does not look behind him.",
        'stop-their-ears':    "He goes down the benches with the wax and does not miss anyone.",
        'bind-me-to-the-mast': "He wants to hear it. That is the whole of the reason.",
        'pass-the-rock':      "Six of them, one for each head, still calling his name.",
        'steer-for-the-whirlpool': "He puts the bow at the other side, where the water goes down instead of where the teeth are.",
        'land-at':            "The cattle are on the headland, and they are not anyone's.",
        'sail-past':          "They can see the cattle from the water. He does not put in.",
        'becalm':             "The wind stops. It does not start again.",
        'endure-the-calm':    "Nobody touches the cattle. They sit on the beach and wait, and on the eighth day there is a little wind out of the north.",
        'consume-provisions': "The corn goes, then the wine, then the last of the salt meat.",
        'slaughter-the-cattle': "{?whom} makes the argument about starving, and it is a good argument, and they do it while he is asleep.",
        'break-the-ship':     "One bolt, from a clear sky, into the mast-step.",
        'the-tide-takes-it':  "By the second tide there is nothing on the sand but sand.",
        'wash-ashore':        "Nine days on the keel of his own ship, and on the tenth a beach. He comes up it on his hands and knees and sleeps under the leaves.",
        'be-kept':            "Seven years. He sits on the shore most days and looks at the water.",
        'refuse-immortality': "She offers him the one thing nobody gets. He says he wants to see his wife, who will die.",
        'take-immortality':   "He takes it. The years stop counting and so does everything else.",
        'build-a-raft':       "Twenty trees, an auger, and a sail she cuts herself.",
        'sail-the-raft':      "Seventeen days on his own timber, and on the eighteenth the storm takes the raft apart under him.",
        'supplicate':         "He comes out of the bushes covered in salt and asks her, very carefully, whether she is a goddess.",
        'tell-your-story':    "He tells it from the horse to the raft, and they do not interrupt him once.",
        'be-conveyed-home':   "He is asleep when they carry him ashore, and asleep when they leave.",
        'ambush-the-prince':  "The young man goes out to the farms one morning and does not come back from them.",
        'land-disguised':     "She puts twenty years on him in about four seconds.",
        'land-openly':        "He walks up the road to his own house with his own face on.",
        'be-known-by-the-scar': "She has his foot in her hands when she finds the ridge above the knee, and the basin goes over.",
        'reveal-yourself':    "The beggar straightens up in the swineherd's hut and stops being a beggar.",
        'string-the-bow':     "He turns it over twice, the way a man checks an instrument, and strings it sitting down.",
        'kill-the-suitors':   "It takes the rest of the afternoon and the hall has to be washed down afterwards.",
        'spare-the-suitors':  "He puts the bow down. It is the strangest thing he has ever done.",
        'make-the-peace':     "She stops the fighting in the road with one sentence.",
        'come-home':          "She asks him to move the bed. He tells her why he cannot, and that is the end of the argument.",
        'agamemnon-comes-home': "Word comes that he got home, and that getting home was the dangerous part.",
        'menelaus-is-blown-south': "Word comes that he is in Egypt, and has been for some years.",
        'ajax-drowns':        "Word comes that he made it onto the rock, said he had survived without the gods, and then the rock came apart.",
    }

    # the choice labels; a parenthesised label is the world's beat, not
    # an offer — the player never picks it, fate does
    GLOSSES = {
        'propose-the-horse':  "propose the horse",
        'storm-the-walls':    "take the walls by storm",
        'enter-the-horse':    "get inside the horse",
        'open-the-horse':     "open the horse at night",
        'sack-the-city':      "sack the city",
        'spare-the-temple':   "leave the temple alone",
        'violate-the-temple': "(the temple is violated)",
        'raise-a-grave':      "raise a grave",
        'claim-the-armour':   "claim the armour",
        'ajax-falls-on-his-sword': "(Ajax and the sword)",
        'sacrifice-to':       "burn something for the god",
        'sail-on':            "put to sea",
        'raid-the-town':      "raid the town",
        'withdraw-at-once':   "get them back aboard before dark",
        'taste-the-lotus':    "(they taste the lotus)",
        'drag-them-back':     "drag them off the beach",
        'enter-the-cave':     "go up to the cave",
        'take-the-cheese':    "take the cheese and go",
        'blind-the-cyclops':  "put out his eye",
        'escape-the-cave':    "go out under the sheep",
        'give-a-false-name':  "tell him your name is Nobody",
        'shout-your-name':    "shout your real name across the water",
        'lay-the-curse':      "(a curse is laid)",
        'take-the-bag':       "take the bag of winds",
        'keep-watch':         "stay awake and steer",
        'open-the-bag':       "(they open the bag)",
        'moor-inside':        "moor inside the harbour",
        'moor-outside':       "moor outside, under the rock",
        'drink-the-cup':      "(they drink what she pours)",
        'take-the-herb':      "take the herb before you go up",
        'free-the-crew':      "make her swear and free them",
        'stay-the-year':      "stay the year",
        'fall-from-the-roof': "(he falls from the roof)",
        'go-down-to-the-dead': "go down and ask",
        'question-the-shade': "question the shade",
        'hear-the-prophecy':  "hear the prophecy",
        'come-back-from-the-dead': "come back up",
        'stop-their-ears':    "wax in every ear",
        'bind-me-to-the-mast': "have them tie you to the mast",
        'pass-the-rock':      "ithaca the course past the rock",
        'steer-for-the-whirlpool': "steer for the whirlpool instead",
        'land-at':            "put in at the island",
        'sail-past':          "sail past without landing",
        'becalm':             "(the wind stops)",
        'endure-the-calm':    "wait it out",
        'consume-provisions': "(the stores run out)",
        'slaughter-the-cattle': "(they take the cattle)",
        'break-the-ship':     "(the ship is broken)",
        'the-tide-takes-it':  "(the tide takes the wreckage)",
        'wash-ashore':        "drift",
        'be-kept':            "(she keeps him)",
        'refuse-immortality': "refuse to be a god",
        'take-immortality':   "take it",
        'build-a-raft':       "build a raft",
        'sail-the-raft':      "put the raft in the water",
        'supplicate':         "go to her with nothing on",
        'tell-your-story':    "tell them the whole thing",
        'be-conveyed-home':   "let them take you home",
        'ambush-the-prince':  "(the suitors move against the prince)",
        'land-disguised':     "come ashore as a beggar",
        'land-openly':        "walk in as yourself",
        'be-known-by-the-scar': "let the old woman wash your feet",
        'reveal-yourself':    "tell your son",
        'string-the-bow':     "string the bow",
        'kill-the-suitors':   "kill them all",
        'spare-the-suitors':  "let them go",
        'make-the-peace':     "make peace",
        'come-home':          "go up to her",
        'agamemnon-comes-home': "(news of Agamemnon)",
        'menelaus-is-blown-south': "(news of Menelaus)",
        'ajax-drowns':        "(news of Ajax)",
    }

    #: the schemas that are nobody's act at all — the world moving
    EVENTS = frozenset({
        'violate-the-temple', 'ajax-falls-on-his-sword', 'taste-the-lotus',
        'lay-the-curse', 'open-the-bag', 'moor-inside', 'drink-the-cup',
        'fall-from-the-roof', 'becalm', 'consume-provisions',
        'slaughter-the-cattle', 'break-the-ship', 'the-tide-takes-it',
        'be-kept', 'ambush-the-prince', 'agamemnon-comes-home',
        'menelaus-is-blown-south', 'ajax-drowns'})

    #: whose act a beat is, where the actor is NOT the first parameter
    #: (the domain's @directed order); everywhere else the first serves
    ACTOR = {
        'drink-the-cup':        'whose',
        'take-the-herb':        'whose',
        'be-conveyed-home':     'whom',
        'make-the-peace':       'whose',
        'be-known-by-the-scar': 'whom',
    }

    # how a name is set in prose; anything absent capitalizes itself
    NAMES = {
        'odysseus': 'Odysseus', 'eurylochus': 'Eurylochus',
        'perimedes': 'Perimedes', 'elpenor': 'Elpenor',
        'polyphemus': 'Polyphemus', 'poseidon': 'Poseidon',
        'athena': 'Athena', 'zeus': 'Zeus', 'helios': 'Helios',
        'aeolus': 'Aeolus', 'circe': 'Circe', 'calypso': 'Calypso',
        'scylla': 'Scylla', 'penelope': 'Penelope',
        'telemachus': 'Telemachus', 'antinous': 'Antinous',
        'teiresias': 'Teiresias', 'ajax': 'Ajax', 'agamemnon': 'Agamemnon',
        'troy': 'Troy', 'ismaros': 'Ismaros',
        'lotus-land': 'the land of the lotus-eaters',
        'cyclops-island': "the cyclops' island", 'aeolia': 'Aeolia',
        'telepylos': 'Telepylos', 'aiaia': 'Aiaia',
        'the-dead': 'the country of the dead', 'strait': 'the strait',
        'thrinacia': 'Thrinacia', 'ogygia': 'Ogygia', 'scheria': 'Scheria',
        'ithaca': 'Ithaca', 'ship': 'the ship', 'cattle': "the sun's cattle",
        'wind-bag': 'the bag of winds', 'moly': 'the black-rooted herb',
        'bow': 'the great bow', 'old-scar': 'the scar',
        'stake': 'the olive stake',
    }

    # how a terminal line reads: keyed by the first atom of the closed
    # conjunction that has an entry; a fate with none shows as its own
    # atoms' words
    ENDINGS = {
        'reunited':         'Home, and known',
        'home':             'Home',
        'took-immortality': "The god's bargain",
        'suitors-spared':   'The hall, left standing',
        'suitors-dead':     'The hall, washed down',
        'cattle-eaten':     "The sun's cattle",
        'held-by':          'Seven years on the shore',
        'sacrilege':        'The temple, and what followed',
        'becalmed':         'Becalmed',
        'troy-fallen':      'Troy, and no further',
    }

    # how a place reads when the player stands in it
    WHERE = {
        'cyclops-island': 'A high shore, and a cave above the beach.',
        'thrinacia':      "The sun's cattle graze the headland.",
        'ogygia':         'An island with one person on it.',
        'aeolia':         'A floating island with a bronze wall round it.',
        'telepylos':      'Deep water inside a mouth of rock.',
        'aiaia':          'Woodsmoke, and a woman singing.',
        'the-dead':       'A trench, and a queue.',
        'strait':         'Two rocks, a mile apart, and no third way through.',
        'scheria':        'A court that has heard of nobody.',
        'ithaca':         'Home, or what is left of it.',
        'troy':           'Ten years of this.',
    }

    # how a mark on the world reads — the residue the player can see
    READS = {
        'blinded':          'the cyclops is blind — {0}',
        'wreckage':         'wreckage on the beach — {0}',
        'mast-broken':      'the mast is broken — {0}',
        'cattle-eaten':     'the sacred cattle have been eaten',
        'sacrilege':        'the temple was violated',
        'provisions-spent': 'the stores are empty',
        'heard-sirens':     'someone here has heard the Sirens',
        'bag-open':         'the bag of winds is open',
        'shade':            '{0} is dead',
        'scar-shown':       'the scar has been seen',
    }

    # how the crew ladder reads, rung by rung
    CREW = {
        'full':    'The crew is at full strength.',
        'thinned': 'The crew is thinned.',
        'remnant': 'A remnant of the crew remains.',
        'alone':   'You are alone.',
    }

    def __init__(self, task, plan, model, horizon=None, cost=None):
        """The engine's digest comes from super(); what is read here is
        this topic's own: `fate`, the terminal conjunction the telling
        closed on — fateClosed/2's F is the tuple of the closed line's
        reified atoms, respelled back to the domain's dashes."""
        super().__init__(task, plan, model, horizon=horizon, cost=cost)
        shown = next((s for s in self.shown if s.match('fateClosed', 2)),
                     None)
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
    def tell(cls, task, name, values):
        """One beat's passage: the schema's template with every
        {?param} filled with a display name."""
        text = cls.TEMPLATES.get(name)
        if text is None:
            return ' '.join(cls.display(w) for w in (name, *values))
        bound = cls._bound(task, name, values)
        return re.sub(r'\{\?([\w-]+)\}',
                      lambda m: cls.display(bound.get(m.group(1), '?')),
                      text)

    @classmethod
    def gloss(cls, task, name, values):
        """One beat's choice label."""
        text = cls.GLOSSES.get(name)
        if text is None:
            return ' '.join(cls.display(w) for w in (name, *values))
        bound = cls._bound(task, name, values)
        return re.sub(r'\{\?([\w-]+)\}',
                      lambda m: cls.display(bound.get(m.group(1), '?')),
                      text)

    @classmethod
    def heros(cls, task, name, values):
        """Is this beat the playing character's own act? An event is
        nobody's; otherwise the actor parameter must be the hero."""
        if name in cls.EVENTS:
            return False
        actor = cls.ACTOR.get(name)
        who = (cls._bound(task, name, values).get(actor) if actor
               else (values[0] if values else None))
        return who == cls.HERO

    @classmethod
    def closing(cls, fate):
        """How the terminal conjunction a telling closed on reads."""
        text = next((cls.ENDINGS[a[0]] for a in fate
                     if a[0] in cls.ENDINGS), None)
        return text or ' '.join(cls.display(w) for a in fate for w in a)

    # --- the state-description engine -------------------------------------

    @classmethod
    def describe(cls, atoms):
        """A state as the player's context: where the hero stands, who
        is still with him, the ship, and every visible mark the world
        carries. `atoms` is any iterable of TRUE ground atoms as
        strings — a weave board or an initial state alike. Every
        sentence traces to one atom; nothing is invented."""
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
        for mark, said in (('inside-horse', 'You are inside the horse.'),
                           ('in-cave', 'You are in the cave.'),
                           ('among-the-dead', 'You are among the dead.')):
            if mark in holds:
                lines.append(said)
        for (keeper,) in holds.get('held-by', ()):
            lines.append(f'{cls.display(keeper)} keeps you here.')

        band = next(iter(holds.get('crew', [()])))
        if band and band[0] in cls.CREW:
            lines.append(cls.CREW[band[0]])
        alive = {a[0] for a in holds.get('alive', ())}
        party = sorted(c for (c,) in holds.get('with', ()) if c in alive)
        if party:
            lines.append('With you: '
                         + ', '.join(map(cls.display, party)) + '.')

        if 'ship-whole' in holds:
            lines.append('The ship is whole.')
        elif 'raft-built' in holds:
            lines.append('There is a raft.')
        else:
            lines.append('You have no ship.')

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
        """The story as text: one passage per beat, closing on how its
        own fate reads."""
        lines = [f'  {i:>2}. ' + self.tell(
                     self.task, ai.action.name,
                     [str(p) for p in ai.actual_parameters])
                 for i, ai in enumerate(self.plan.actions, 1)]
        if self.fate:
            lines.append('      — ' + self.closing(self.fate))
        return '\n'.join(lines)
