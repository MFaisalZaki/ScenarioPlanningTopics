"""The weave: which parts of a scenario set are the same story.

Every scenario of one run opens on the same board, and effects are
deterministic, so two tellings that agree beat for beat stand in the
same states for exactly as long as they agree: a shared beat-prefix is
a shared stretch of world, not a coincidence of wording. Beats compare
by grounded identity — the mapped-back action and its parameters —
never by a folded display name: identity is what carries the
shared-states guarantee.

`shared_prefixes` is the fork half: every prefix two or more tellings
share, computed by comparison rather than read off the construction,
so it also catches unpinned agreement.

`graph` is the whole cloth: the tellings merged into one story graph.
Two positions are ONE node exactly when they stand on the same board
(full state, statics aside — each telling replayed once through
unified_planning's own simulator) and tell the same future (their
whole remaining subtree of beats agrees). Prefix sharing falls out of
the trie by construction; the merge folds re-converging suffixes and
subtrees together bottom-up, so every path through the graph is still
exactly one told telling — deduplicated, never recombined. Merging on
board alone (recombined pasts and tails) and merging on the relevant
projection of state (boards differing only in fluents no future
reads) are deliberate NON-features for now: the first changes what
the graph means, the second needs the causal-link machinery.

Generic for the same reason `ScenarioEngine.forks()` is: nothing here
names a fluent, an action class or a constant. A telling is read as a
plan against a task, which is all any topic's telling ever is — so
the weave of a geopolitical window and the weave of a rewind game are
the same computation.

`graph` is also attached onto `ScenarioSet`, so a run's own set can
be asked for it directly (`scenarios.graph()`).
"""

from .scenario import ScenarioSet


def beat(ai):
    """One beat's grounded identity: the action and its parameters —
    the comparison that carries the shared-states guarantee."""
    return (ai.action.name, tuple(map(str, ai.actual_parameters)))


def beats(scenario):
    """A telling as comparable data: (beat, ...) in story order,
    hashable so a prefix can key a map."""
    return tuple(beat(ai) for ai in scenario.plan.actions)


def shared_prefixes(scenarios):
    """Every beat-prefix two or more of the scenarios share, and who
    shares it: {prefix: sorted indices into `scenarios`}.

    Prefixes nest — a set sharing three beats also appears at depths
    one and two — so the map reads as the fork tree flattened: the
    members at depth d+1 partition the members at depth d."""
    groups = {}
    for i, scenario in enumerate(scenarios):
        told = beats(scenario)
        for depth in range(1, len(told) + 1):
            groups.setdefault(told[:depth], []).append(i)
    return {prefix: members
            for prefix, members in groups.items() if len(members) > 1}


def graph(scenarios):
    """The run's tellings merged into one story graph.

    Returns a list of nodes, nodes[0] the opening board: each is
    {'kids': {beat: node index}, 'told': [indices of scenarios that
    close here], 'through': [indices of scenarios that pass here],
    'board': frozenset of (atom, value) strings — the state the node
    stands on, which is what a narrator describes at a choice point}.
    A node with two or more incoming edges is a JOIN: different pasts
    standing on one board with one future — what the prefix map
    structurally cannot see."""
    # imported here rather than at module scope: `import polyscene`
    # attaches the weave, and unified_planning is the heaviest thing in
    # the dependency set — the same reason engine.py defers aspplanners
    import unified_planning.shortcuts as ups

    scenarios = list(scenarios)
    if not scenarios:
        return []
    task = scenarios[0].task
    static = task.get_static_fluents()
    atoms = [a for a in task.initial_values if a.fluent() not in static]

    def board(state):
        return frozenset((str(a), str(state.get_value(a))) for a in atoms)

    # the trie over beats, each node carrying its board — read off a
    # replay of any one telling through it (determinism makes every
    # telling through a node agree on its board)
    trie = [{'kids': {}, 'told': [], 'through': [], 'board': None}]
    with ups.SequentialSimulator(task) as sim:
        for i, scenario in enumerate(scenarios):
            state = sim.get_initial_state()
            if trie[0]['board'] is None:
                trie[0]['board'] = board(state)
            trie[0]['through'].append(i)
            at = 0
            for ai in scenario.plan.actions:
                state = sim.apply(state, ai)
                assert state is not None, f'beat not applicable: {ai}'
                nxt = trie[at]['kids'].get(beat(ai))
                if nxt is None:
                    trie.append({'kids': {}, 'told': [], 'through': [],
                                 'board': board(state)})
                    nxt = len(trie) - 1
                    trie[at]['kids'][beat(ai)] = nxt
                at = nxt
                trie[at]['through'].append(i)
            trie[at]['told'].append(i)

    # the merge, bottom-up: children are created after their parent,
    # so reverse insertion order folds leaves first. Equal key —
    # board, future subtree, closes-here — is one node.
    canon, merged, mid_of = {}, [], {}
    for t in range(len(trie) - 1, -1, -1):
        node = trie[t]
        kids = frozenset((b, mid_of[c]) for b, c in node['kids'].items())
        key = (node['board'], kids, bool(node['told']))
        mid = canon.get(key)
        if mid is None:
            canon[key] = mid = len(merged)
            merged.append({'kids': dict(kids), 'told': [], 'through': [],
                           'board': node['board']})
        merged[mid]['told'].extend(node['told'])
        merged[mid]['through'].extend(node['through'])
        mid_of[t] = mid

    # renumber from the root, depth-first, so nodes[0] opens the story
    out, seen = [], {}
    def take(mid):
        if mid in seen:
            return seen[mid]
        seen[mid] = len(out)
        node = {'kids': {}, 'told': sorted(set(merged[mid]['told'])),
                'through': sorted(set(merged[mid]['through'])),
                'board': merged[mid]['board']}
        out.append(node)
        for b, c in sorted(merged[mid]['kids'].items()):
            node['kids'][b] = take(c)
        return seen[mid]
    take(mid_of[0])
    return out


#: a run's own set can be asked for its weave directly — the set is
#: exactly the argument `graph` wants, so this is the same function
#: under the name it reads best at the call site
ScenarioSet.graph = graph
