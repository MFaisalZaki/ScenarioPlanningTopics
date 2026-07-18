%% shapes.lp — opt-in narrative constraints, composable.
%%
%% WHAT IT DOES: each shape/1 fact (all four are standing defaults —
%% defaults.lp; task.shapes for a bare generator) carves which
%% stories are admissible; the objectives —
%% outcome pricing when present, the surprise minimum always — still
%% pick the most plausible telling WITHIN the shape, and multiple
%% shapes conjoin:
%%
%%   shape("escalation")        tension only rises: some dyad ends
%%                              higher on the ladder than it started,
%%                              and no beat steps any dyad down
%%   shape("crisis_diplomacy")  an escalation is answered on its own
%%                              dyad: the pair that escalated later
%%                              opens talks or steps back down
%%   shape("multi_theater")     the story spans two disjoint theaters:
%%                              two beats whose scored pairs share no
%%                              participant (the cast-connectivity
%%                              rule still applies, so the theaters
%%                              must be bridged by a shared later
%%                              participant or a read of a caused
%%                              fact — small worlds may admit none)
%%   shape("plot")              the story is ONE plot: every beat's
%%                              surviving write is part of what the
%%                              week ends up changing, or feeds a
%%                              later justified beat through a causal
%%                              link — the focal justification with
%%                              the goal generalized to ALL net
%%                              changes (and, as with a focal, the
%%                              goal defines done: a plot may rest on
%%                              any justified beat, landmark or not)
%%
%% HOW: a per-beat ladder/talks track (levelAt/talksAt, grounded only
%% when a shape asks) gives the direction of movement via a rank
%% table; the plot shape contributes generalized goal marks to
%% focal.lp's shared justification machinery and switches it on with
%% its own needsJustification rule. A shape the encoding does not
%% know admits no story at all rather than silently unconstraining.
%%
%% REQUIRES: report.lp (ladder/symTie vocabulary, init*/end* atoms,
%% via the hasReport gate this file also raises); focal.lp's
%% writer/supports/justified for shape("plot"); costPair from
%% plausibility.lp for multi_theater.
%% ENABLED BY: shape/1 facts; inert without them.

#program base.

#defined shape/1.
hasShape :- shape(_).

% shapes read the report vocabulary (initLevel/endLevel)
hasReport :- hasShape.

% plot runs the shared justification machinery (focal.lp)
needsJustification :- shape("plot").

% a shape must be one the encoding knows — a typo'd shape admits no
% story at all rather than silently unconstraining
knownShape("escalation"). knownShape("crisis_diplomacy").
knownShape("multi_theater"). knownShape("plot").
:- shape(S), not knownShape(S).

% the ladder as numbers, for direction of movement
rank("neutral", 0). rank("tense", 1). rank("hostile", 2).
rank("in_conflict", 3).

% per-beat ladder and talks tracking, from the opening state on
% (only ground when a shape asks)
levelAt(A, B, L, 0) :- hasShape, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), 0).
talksAt(A, B, 0) :- hasShape, A < B,
    holds(variable(("talks", A, B)), value(variable(("talks", A, B)), true), 0).

#program step(t).

levelAt(A, B, L, t) :- hasShape, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
talksAt(A, B, t) :- hasShape, A < B,
    holds(variable(("talks", A, B)), value(variable(("talks", A, B)), true), t).

escalated(A, B, t)   :- levelAt(A, B, L1, t-1), levelAt(A, B, L2, t),
                        rank(L1, R1), rank(L2, R2), R2 > R1.
deescalated(A, B, t) :- levelAt(A, B, L1, t-1), levelAt(A, B, L2, t),
                        rank(L1, R1), rank(L2, R2), R2 < R1.
talksOpened(A, B, t) :- talksAt(A, B, t), not talksAt(A, B, t-1).

#program check(t).

% escalation: tension only rises, and somewhere it actually rose
netEscalation :- initLevel(A, B, From), endLevel(A, B, To),
                 rank(From, RF), rank(To, RT), RT > RF.
:- shape("escalation"), not netEscalation.
:- shape("escalation"), deescalated(_, _, _).

% crisis diplomacy: some escalation is answered on its own dyad —
% talks open there later, or the pair later steps back down
answered :- escalated(A, B, T1), talksOpened(A, B, T2), T1 < T2.
answered :- escalated(A, B, T1), deescalated(A, B, T2), T1 < T2.
:- shape("crisis_diplomacy"), not answered.

% multi-theater: two beats whose scored pairs share no participant
twoTheaters :- costPair(T1, A1, B1), costPair(T2, A2, B2),
               A1 != A2, A1 != B2, B1 != A2, B1 != B2.
:- shape("multi_theater"), not twoTheaters.

% plot: the goal is EVERYTHING the week ends up changing — the focal
% goal marks generalized to every net change, feeding the shared
% justification machinery (writer/supports/justified in focal.lp)
goalMark(variable((L, A, B)), value(variable((L, A, B)), true))  :- shape("plot"), shifted(A, B, _, L).
goalMark(variable((L, B, A)), value(variable((L, B, A)), true))  :- shape("plot"), shifted(A, B, _, L).
goalMark(variable((R, A, B)), value(variable((R, A, B)), true))  :- shape("plot"), gained(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), true))  :- shape("plot"), gained(R, A, B), symTie(R).
goalMark(variable((R, A, B)), value(variable((R, A, B)), false)) :- shape("plot"), lost(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), false)) :- shape("plot"), lost(R, A, B), symTie(R).

% every beat earns its place in the plot
:- query(t), shape("plot"), acted(T), not justified(T).
