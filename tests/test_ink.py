"""The story graph as ink, checked against hand-knowable roads.

Every road here is a legal walk of the wine-dark world (the renderer
replays them through the simulator to put a board on every knot), and
every word is the narration class's own: the passage templates with
parameters filled, choice labels, the ending read from the fate, and
the board described where the player chooses. The graph structure
itself is test_weave's business; here the checks are the voice.
"""

from types import SimpleNamespace

import unified_planning.shortcuts as ups

from winedark import WineDarkScenario, WineDarkTopic
from winedark.ink import to_ink

from conftest import ai as _ai

ups.get_environment().credits_stream = None


def scen(task, road, fate=None):
    """A telling as the renderer needs it: plan, task, fate."""
    return SimpleNamespace(task=task, plan=SimpleNamespace(actions=road),
                           fate=fate)


def test_the_prose_and_the_context_are_the_voices_own():
    topic = WineDarkTopic()
    task = topic.ground()
    road = [_ai(task, 'sail-on', 'odysseus', 'troy', 'telepylos'),
            _ai(task, 'moor-inside', 'odysseus', 'telepylos'),
            _ai(task, 'wash-ashore', 'odysseus', 'telepylos', 'ogygia'),
            _ai(task, 'be-kept', 'calypso', 'odysseus', 'ogygia'),
            _ai(task, 'take-immortality', 'odysseus', 'calypso')]
    ink = to_ink(topic, [scen(task, road, [('took-immortality',)])])

    # the passage templates verbatim...
    assert 'He takes it. The years stop counting and so does everything else.' in ink
    # ...every placeholder filled with a display name...
    assert '{?' not in ink
    # ...a linear road offers no choices...
    assert '* [' not in ink
    # ...the opening knot describes the opening board...
    assert 'Troy. Ten years of this.' in ink
    assert 'With you: Eurylochus, Perimedes.' in ink
    # ...and the ending is the closed fate's own reading
    assert "The god's bargain" in ink
    assert ink.count('-> END') == 1


def test_twin_choices_are_told_apart():
    # two sails out of Troy share the gloss "put to sea": the landfall
    # that separates the roads must reach the label, or the fork is
    # invisible to the player
    topic = WineDarkTopic()
    task = topic.ground()
    roads = [
        [_ai(task, 'sail-on', 'odysseus', 'troy', 'telepylos'),
         _ai(task, 'moor-inside', 'odysseus', 'telepylos'),
         _ai(task, 'wash-ashore', 'odysseus', 'telepylos', 'ogygia'),
         _ai(task, 'be-kept', 'calypso', 'odysseus', 'ogygia'),
         _ai(task, 'take-immortality', 'odysseus', 'calypso')],
        [_ai(task, 'sail-on', 'odysseus', 'troy', 'strait'),
         _ai(task, 'steer-for-the-whirlpool', 'odysseus', 'scylla', 'strait'),
         _ai(task, 'wash-ashore', 'odysseus', 'strait', 'ogygia'),
         _ai(task, 'be-kept', 'calypso', 'odysseus', 'ogygia'),
         _ai(task, 'take-immortality', 'odysseus', 'calypso')]]
    ink = to_ink(topic, [scen(task, r, [('took-immortality',)])
                         for r in roads])

    choices = [l.strip() for l in ink.splitlines() if l.startswith('* [')]
    assert len(choices) == 2
    assert len(set(choices)) == 2
    assert all(c.startswith('* [put to sea — ') for c in choices)


def test_the_worlds_forks_are_fates_not_the_players():
    # the same crossing, but who opens the bag differs: no beat of the
    # fork is the hero's own act, so no choice is offered — fate
    # shuffles the world's roads
    topic = WineDarkTopic()
    task = topic.ground()
    prefix = [_ai(task, 'sail-on', 'odysseus', 'troy', 'aeolia'),
              _ai(task, 'take-the-bag', 'odysseus', 'aeolus', 'wind-bag',
                  'aeolia')]
    roads = [prefix + [_ai(task, 'open-the-bag', 'eurylochus', 'wind-bag')],
             prefix + [_ai(task, 'open-the-bag', 'perimedes', 'wind-bag')]]
    ink = to_ink(topic, [scen(task, r) for r in roads])

    assert '* [' not in ink
    assert '{shuffle:' in ink
    assert ink.count('- -> e') == 2


def test_a_mixed_fork_offers_the_heros_beats_and_one_let_it_happen():
    # the hero can put to sea, or the crew opens the bag: his beat is a
    # choice, the world's is a single "(let it happen)"
    topic = WineDarkTopic()
    task = topic.ground()
    prefix = [_ai(task, 'sail-on', 'odysseus', 'troy', 'aeolia'),
              _ai(task, 'take-the-bag', 'odysseus', 'aeolus', 'wind-bag',
                  'aeolia')]
    roads = [prefix + [_ai(task, 'sail-on', 'odysseus', 'aeolia', 'strait')],
             prefix + [_ai(task, 'open-the-bag', 'eurylochus', 'wind-bag')]]
    ink = to_ink(topic, [scen(task, r) for r in roads])

    choices = [l for l in ink.splitlines() if l.startswith('* [')]
    assert len(choices) == 2
    assert any(c.startswith('* [put to sea') for c in choices)
    assert '* [(let it happen)]' in ink
    assert '{shuffle:' not in ink


def test_describe_reads_the_board_and_only_the_board():
    # the state-description engine: atoms in, the player's context out,
    # every sentence traceable to an atom it was given
    task = WineDarkTopic().ground()
    atoms = [str(e) for e, v in task.explicit_initial_values.items()
             if v.is_true()]
    text = WineDarkScenario.describe(atoms)

    assert 'Troy. Ten years of this.' in text
    assert 'The crew is at full strength.' in text
    assert 'With you: Eurylochus, Perimedes.' in text
    assert 'The ship is whole.' in text
    # the residue the opening board already carries
    assert 'Elpenor is dead.' in text
    # nothing the board does not say
    assert 'blind' not in text

    # and after the whirlpool: no ship, nobody left beside you
    text = WineDarkScenario.describe(
        ['at(odysseus, ogygia)', 'crew(alone)', 'held-by(calypso)'])
    assert 'Ogygia. An island with one person on it.' in text
    assert 'Calypso keeps you here.' in text
    assert 'You are alone.' in text
    assert 'You have no ship.' in text
