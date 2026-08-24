"""The story graph as ink.

`to_ink` renders a run's tellings as one ink script: the STRUCTURE is
the weave's merged story graph (`weave.graph` — shared prefixes are
shared knots by construction, re-converging suffixes fold into one),
and every WORD is the topic's narration class
(`topic.scenario_class`): a beat's passage rides its edge, a choice
is labelled by its gloss, a leaf closes on how its telling's own
`fate` reads, and a knot where the player chooses opens with the
narration engine's description of the board it stands on — the
player's context, every sentence traceable to a state atom.

The character playing is FIXED: a choice belongs to the player only
when the narration class says the beat is the hero's own act. A fork
the world makes (an event, another agent's beat) is fate's, not the
player's: alone it plays as a shuffle, and beside the hero's own
options it is one "(let it happen)".

This one lives with the TOPIC rather than in the engine, and the split
is the whole architecture in miniature: `polyscene.weave` computes the
graph out of nothing but plans and a task, so it is generic and ships
with the engine; every word on it comes through hooks — `tell`,
`gloss`, `heros`, `describe`, `closing`, `display` — that only this
topic's narration class defines. A renderer that needs a voice belongs
next to the voice.
"""

from polyscene import graph


def to_ink(topic, scenarios):
    """The tellings of `scenarios` as ink source, one knot per node of
    their merged story graph. Needs each scenario's `plan`, `task` and
    `fate` — the run's own scenario objects."""
    voice = topic.scenario_class
    scenarios = list(scenarios)
    task = scenarios[0].task
    nodes = graph(scenarios)

    out = [f'// {topic.name} — the story graph, generated from the weave.'
           ' Do not edit.',
           '-> n0']
    tails = []   # deferred knots: world-edges and their shuffles

    def edge_knot(b, c):
        """A knot for a world edge fate diverts to: the beat's passage,
        then its target."""
        name = f'e{len(tails)}'
        tails.append((name, [voice.tell(task, *b), f'-> n{c}']))
        return name

    def ending(node):
        fate = scenarios[node['told'][0]].fate
        return [voice.closing(fate)] if fate else []

    for i, node in enumerate(nodes):
        out += ['', f'== n{i} ==']
        kids = sorted(node['kids'].items())

        # the player's context: the board, described, wherever the
        # story opens or the player is about to choose
        if i == 0 or len(kids) > 1:
            context = voice.describe(a for a, v in node['board']
                                     if v == 'true')
            out += context.splitlines()

        if not kids:
            out += ending(node) + ['-> END']
            continue
        if len(kids) == 1 and not node['told']:
            (b, c), = kids
            out += [voice.tell(task, *b), f'-> n{c}']
            continue

        # a fork: the hero's beats are choices, the world's are fate's
        players = [(b, c) for b, c in kids if voice.heros(task, *b)]
        world = [(b, c) for b, c in kids if not voice.heros(task, *b)]
        labels = [voice.gloss(task, *b) for b, _ in players]
        for k, (b, c) in enumerate(players):
            label = labels[k]
            if labels.count(label) > 1:
                # a fork the player cannot tell apart is no fork: the
                # first argument that differs between the twins joins
                # the label
                twins = [tb[1] for (tb, _), tl in zip(players, labels)
                         if tl == label]
                at = next((p for p in range(len(b[1]))
                           if len({t[p] for t in twins}) > 1), None)
                if at is not None:
                    label = f'{label} — {voice.display(b[1][at])}'
            out += [f'* [{label}]',
                    '    ' + voice.tell(task, *b),
                    f'    -> n{c}']
        if world and not players and not node['told']:
            out.append('{shuffle:')
            out += [f'- -> {edge_knot(b, c)}' for b, c in world]
            out.append('}')
        elif len(world) == 1:
            b, c = world[0]
            out += ['* [(let it happen)]',
                    '    ' + voice.tell(task, *b),
                    f'    -> n{c}']
        elif world:
            name = f'w{i}'
            branches = [f'- -> {edge_knot(b, c)}' for b, c in world]
            tails.append((name, ['{shuffle:'] + branches + ['}']))
            out.append(f'* [(let it happen)] -> {name}')
        if node['told']:
            out += ['* [(the story ends here)]'] \
                 + ['    ' + line for line in ending(node)] \
                 + ['    -> END']

    for name, lines in tails:
        out += ['', f'== {name} =='] + lines
    return '\n'.join(out) + '\n'
