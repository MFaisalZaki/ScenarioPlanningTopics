%% outcome: the single most plausible sound story of the window — the
%% whole encoding in one file.
%%
%% Loaded on top of aspplanner's sequential-horizon encoding with its
%% exactly-one-action-per-step rule FILTERED OUT (the driver removes it
%% from ASPPlanner.encoding_terms()). Four jobs, in the order they
%% appear below:
%%
%%   PACING — the horizon is a window, not a quota: at most one event
%%   per beat, and a story may end before the horizon — fewer beats
%%   multiply fewer probabilities, so the most plausible outcome is
%%   often one that settles early.
%%
%%   SOUNDNESS — the story is one causally connected plot that moves
%%   forward and ends at a resting point: every event after the first
%%   involves an actor already in the cast or reads a fact an earlier
%%   event wrote; every beat changes the world; no beat erases
%%   everything its predecessor did; no beat repeats its predecessor,
%%   and no event is told more than twice — repetition is padding,
%%   not plot; a story that stops early must stop at a LANDMARK (a
%%   stabilizing move, or a punchline that is itself the end state) —
%%   an open thread at the horizon is a legitimate cliffhanger, the
%%   window simply ended.
%%
%%   PLAUSIBILITY — the observed GDELT record enters as integer
%%   surprise weights (eventCost/4: -100 * log10 of each event class's
%%   smoothed share on each acting pair, compiled by the generator).
%%   No single beat may be wildly against the record (surpriseMax),
%%   and total surprise is MINIMIZED: the optimal model is the most
%%   plausible story the world model admits, at whatever length.
%%   Opt-in, a quietCost/1 fact prices each beat the story leaves
%%   quiet — stopping early is no longer free, so busy windows extend
%%   the story; without the fact quiet stays free (the old behavior).
%%
%%   FOCAL SHIFT — the optional focal-country question, inert without
%%   a focalCountry/1 fact: the story must move the focal country's
%%   standing, every beat must be justified toward that change, and
%%   the net relation changes are #shown for the end-of-story report
%%   (the section carries its own detailed header, below).
%%
%%   OUTCOME PRICING — optional, inert without transitionCost/3 facts:
%%   every dyad's net weekly outcome is priced by measured
%%   week-over-week transition frequencies and minimized above the
%%   beat-level surprise (its own header, below).
%%
%%   STORY SHAPES — optional, inert without shape/1 facts: opt-in
%%   narrative constraints (escalation, crisis_diplomacy,
%%   multi_theater) carving which stories are admissible; the
%%   objectives pick the most plausible telling within the shape
%%   (its own header, below).

#script (python)
import re
from clingo.symbol import String

def base(name):
    """Fold a compiled action-variant name back to the lifted name:
    the disjunctive-conditions remover splits or-preconditions into
    "name_0", "name_1", ... variants."""
    return String(re.sub(r'_[0-9]+$', '', name.string))
#end.

%% ======================================================================
%% PACING: the horizon is a window, not a quota.
%%
%% In place of the base encoding's exactly-one-action rule: at most one
%% event per beat, and a story may end before the horizon. What counts
%% as a legitimate resting point is the landmark-endings rule's
%% business; this section only supplies the stop mechanics.
%% ======================================================================

#program step(t).

% at most one event per beat; a beat with no event ends the story
{occurs(Action, t) : action(Action)} 1.

acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% a stop is a commitment: the world stays quiet to the window's edge —
% "and then, after a pause, things pick back up" is a longer story, not
% a shorter one
:- acted(t), stopped(t-1).

% the empty story is not a scenario
:- stopped(t), t == 1.

%% ======================================================================
%% SOUNDNESS and PLAUSIBILITY: the story machinery.
%% ======================================================================

#program base.

#defined eventCost/4.
#defined surpriseMax/1.
#defined quietCost/1.

% resting points a story may end on before the horizon:
% stabilizing moves — the situation settles...
landmark("ceasefire"). landmark("negotiate"). landmark("deescalate").
landmark("concede").   landmark("crackdown"). landmark("demobilize").
landmark("lift_sanctions"). landmark("recover"). landmark("forge_ties").
% ...and punchline moves — the event is itself the end state
landmark("attack"). landmark("strike"). landmark("join_war").
landmark("impose_sanctions"). landmark("sanction_dependent").
landmark("sanction_supplier").
% the v9 incident tier: a clash, an expulsion, or an arms package is
% a resting point too (names inert on older domains)
landmark("skirmish"). landmark("expel_diplomats"). landmark("arm_ally").
% the v11 realignments: a treaty, a defection, or a renunciation is a
% punchline ending
landmark("form_alliance"). landmark("defect_to").
landmark("renounce_alliance").
% the v12 domestic tier: capitulation and collapse are resting points,
% an uprising is a punchline cliffhanger
landmark("yield_to_pressure"). landmark("rise_up").
landmark("government_falls").

% compiled name -> lifted name, derived from the action rules the task
% facts introduce (eventCost is keyed by the lifted vocabulary)
actionName(N) :- action(action((N, _))).
actionName(N) :- action(action((N, _, _))).
actionName(N) :- action(action((N, _, _, _))).
actionName(N) :- action(action((N, _, _, _, _))).
actionBase(N, @base(N)) :- actionName(N).

% explicit-true tracking starts at the opening state
trueAt(V, 0) :- holds(V, value(V, true), 0).

% closed-world falsity at the opening state: the base encoding
% initializes holds/3 from initialState/2 alone, and the compiler
% deliberately leaves negative preconditions "on the runtime path" —
% so a boolean fluent never true in the opening state must hold false
% explicitly, or every (not (fluent ...)) precondition on it is
% unsatisfiable at beat 1 (inertia then carries the false forward)
holds(V, value(V, false), 0) :- variable(V), not numVariable(V),
                                not holds(V, value(V, true), 0).

#program step(t).

% --- event shape: name and participants, by action arity --------------

eventName(t, N) :- occurs(action((N, _)), t).
eventName(t, N) :- occurs(action((N, _, _)), t).
eventName(t, N) :- occurs(action((N, _, _, _)), t).
eventName(t, N) :- occurs(action((N, _, _, _, _)), t).

involves(t, C) :- occurs(action((_, C)), t).
involves(t, C) :- occurs(action((_, C, _)), t).
involves(t, C) :- occurs(action((_, _, C)), t).
involves(t, C) :- occurs(action((_, C, _, _)), t).
involves(t, C) :- occurs(action((_, _, C, _)), t).
involves(t, C) :- occurs(action((_, _, _, C)), t).
involves(t, C) :- occurs(action((_, C, _, _, _)), t).
involves(t, C) :- occurs(action((_, _, C, _, _)), t).
involves(t, C) :- occurs(action((_, _, _, C, _)), t).
involves(t, C) :- occurs(action((_, _, _, _, C)), t).

% --- soundness: one connected plot -------------------------------------

castBefore(C, t) :- involves(t-1, C).
castBefore(C, t) :- castBefore(C, t-1).

wroteBefore(V, Val, t) :- caused(V, Val, t-1).
wroteBefore(V, Val, t) :- wroteBefore(V, Val, t-1).

connected(t) :- involves(t, C), castBefore(C, t).
connected(t) :- occurs(A, t), precondition(A, V, Val), wroteBefore(V, Val, t).

:- acted(t), t > 1, not connected(t).

% --- soundness: forward motion ------------------------------------------

% boolean value flips (false is implicit until first made false, so
% flips are detected against explicit-true tracking; numerics are
% cumulative marks, not reversals)
flippedTo(V, true, t)  :- caused(V, value(V, true), t), not trueAt(V, t-1),
                          not numVariable(V).
flippedTo(V, false, t) :- caused(V, value(V, false), t), trueAt(V, t-1).
trueAt(V, t) :- holds(V, value(V, true), t).

someMark(t)   :- flippedTo(_, _, t).
numChanged(t) :- occurs(A, t), numEffect(A, _, D), D != 0.
numChanged(t) :- occurs(A, t), numAssign(A, _, _).

% every beat changes the world
:- acted(t), not someMark(t), not numChanged(t).

% no beat erases EVERY mark its predecessor left — reversals need an
% intervening beat
flippedBack(V, t) :- flippedTo(V, _, t-1), flippedTo(V, _, t).
survivorOf(t-1)  :- flippedTo(V, _, t-1), not flippedBack(V, t).
:- acted(t), someMark(t-1), not survivorOf(t-1).

% --- soundness: landmark endings -----------------------------------------

% the first quiet beat closes the story: its final event must be a
% landmark (stories that run to the horizon never trigger this). Under
% justification — a focal question, or shape("plot") — the goal
% defines done: a story may rest once every beat is justified toward
% its changes, so landmarks govern only the unjustified telling
:- stopped(t), acted(t-1), eventName(t-1, N), actionBase(N, B),
  not landmark(B), not needsJustification.

% no story ends mid-protest: an unanswered protest is a hanging thread
:- stopped(t), acted(t-1),
  holds(variable(("protesting", P, G)), value(variable(("protesting", P, G)), true), t-1).

% --- plausibility: the observed record --------------------------------

% the pair the news feed scores this event on: its first two
% parameters, or its only one twice (demobilize, recover)
costPair(t, A, A) :- occurs(action((_, A)), t).
costPair(t, A, B) :- occurs(action((_, A, B)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _)), t).
costPair(t, A, B) :- occurs(action((_, A, B, _, _)), t).

stepCost(t, W) :- eventName(t, N), actionBase(N, B), costPair(t, A, C),
                  eventCost(B, A, C, W).

% pricing time (opt-in): a quiet beat is an event too — "nothing
% reportable happened" — and costs quietCost, so a story that settles
% early buys its remaining quiet and the probability reads
% P(events) * P(quiet rest of the window)
stepCost(t, L) :- stopped(t), quietCost(L).

% no event beat may be wildly against the observed record (the floor
% prunes events only, never the priced quiet)
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).

% the most plausible story wins
#minimize { W, t : stepCost(t, W) }.

% --- soundness: narrative repetition --------------------------------------

% no beat repeats its predecessor: the same event twice in a row is a
% continuation, not a development — something must happen in between.
% (Identity is the compiled ground action; or-branch variants of one
% action count separately — close enough in practice.) Boolean-only
% repeats were already vacuous; this reins in the numeric-effect
% actions (offensive, recover, provide-aid) the vacuity check exempts
:- occurs(A, t), occurs(A, t-1).

#program check(t).

% ...and the third telling of the same event is padding, not plot: no
% identical beat appears more than twice in one story
:- query(t), action(A), 3 <= #count { T : occurs(A, T), T = 1..t }.

%% ======================================================================
%% FOCAL SHIFT: the story must move the focal country's standing.
%%
%% Inert without a focalCountry/1 fact (the driver emits one when
%% task.focal is set — main.py's --focal). With one, four jobs:
%%
%%   REPORT — where every dynamic dyadic relation STANDS at the story's
%%   end against the opening state, net of reversals: ladder shifts
%%   (shifted/4 — neutral/tense/hostile/in_conflict, exactly one level
%%   per dyad by the domain invariant) and ties gained or lost
%%   (gained/3, lost/3 — partners, talks, sanctions, aid). The atoms
%%   are #shown; the driver reads them off the model as
%%   Scenario.changes. The report has its own gate, reportChanges —
%%   implied by hasFocal, and also emitted alone (task.report_changes,
%%   e.g. by the backtest) to read the end state of an OPEN-ENDED
%%   story: pure derivation rules, no constraint attached, so the
%%   optimum is unchanged.
%%
%%   CONSTRAINT — at least one of those changes involves the focal
%%   country: the solve returns a sound story in which the focal
%%   country's relation to someone is different at the end.
%%
%%   JUSTIFICATION — every beat earns its place: an event is justified
%%   if a write of its still stands as part of a net focal change when
%%   the window closes, or if a later justified event read a fact it
%%   wrote (or leaned on a resource it moved). Relevance is structural,
%%   not an accident of the objective — the observed record can price
%%   a beat at nearly nothing, and an unpriced free-rider is still out.
%%   The surprise #minimize (above) stays underneath as the tie-breaker
%%   picking the most plausible telling among the justified stories,
%%   and the goal defines done: a focal story may rest on any justified
%%   beat (the landmark endings are gated on the focal's absence).
%%
%%   OBJECTIVE (opt-in) — a maximizeLadderShifts fact (main.py's
%%   --maximize-shifts) puts the BREADTH of the focal country's ladder
%%   movement above plausibility: maximize how many countries the focal
%%   ladder ends shifted with (priority 2, the top), and among the
%%   widest stories let the lower levels (outcome pricing at 1 when
%%   present, the surprise minimum at 0) pick the telling.
%%
%% Symmetric relations (the ladder, partners, talks) are maintained in
%% both directions by every action and initialised both ways, so one
%% canonical reading (A < B) is the whole story; sanctions and aid keep
%% their direction. A story that settles early keeps its final state to
%% the horizon by inertia, so reading the end at query(t) is exact —
%% and a change made mid-story and undone by the end is no change.
%%
%% Requires the base encoding's vocabulary (initialState, holds, query,
%% caused, precondition, numPrecondition, numEffect, numAssign) and the
%% pacing section's acted/1.
%% ======================================================================

#program base.

#defined focalCountry/1.
#defined maximizeLadderShifts/0.
#defined reportChanges/0.
#defined electFocal/0.
hasFocal :- focalCountry(_).

% the solver may elect the protagonist itself (main.py's --focal auto):
% exactly one country becomes focal, and the objectives decide which —
% the country whose standing most plausibly changes this window. Every
% downstream focal rule (constraint, justification, report, breadth)
% applies to the elected country unchanged.
1 { focalCountry(C) : has(C, type("country")) } 1 :- electFocal.
#show focalCountry/1.

% a focal question always carries its report; the driver may also ask
% for the report alone (reportChanges fact), constraint-free
hasReport :- reportChanges.
hasReport :- hasFocal.

% the justification machinery runs for a focal question and for
% shape("plot") — the open-ended "one plot" telling (see the story
% shapes section)
needsJustification :- hasFocal.
needsJustification :- shape("plot").

% the dynamic dyadic vocabulary: the security ladder (exactly one
% level holds per dyad), the symmetric ties, and the directed ties
% (mobilized is directed on cameo-v10; on older unary domains no such
% dyadic variables exist and the entry is inert)
ladder("neutral"). ladder("tense"). ladder("hostile"). ladder("in_conflict").
symTie("partners"). symTie("talks").
symTie("allied").   % dynamic on cameo-v11; inert on older domains
dirTie("sanctions"). dirTie("aid"). dirTie("mobilized").

% where every dyad stands as the story opens
initLevel(A, B, L) :- hasReport, ladder(L), A < B,
    initialState(variable((L, A, B)), value(variable((L, A, B)), true)).
initTie(R, A, B)   :- hasReport, symTie(R), A < B,
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).
initTie(R, A, B)   :- hasReport, dirTie(R),
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).

% the numeric fluents each action reads (either comparison side)
numReads(A, V) :- needsJustification, numPrecondition(A, _, expr(V, _), _), V != none.
numReads(A, V) :- needsJustification, numPrecondition(A, _, _, expr(V, _)), V != none.

% the domestic vocabulary: per-country street states (group-shaped
% except reformed), reported alongside the dyadic relations
domState("discontent"). domState("protesting"). domState("repressed").
domState("uprising").

initDomestic(S, G) :- hasReport, domState(S),
    initialState(variable((S, P, G)), value(variable((S, P, G)), true)).
initDomestic("reformed", G) :- hasReport,
    initialState(variable(("reformed", G)), value(variable(("reformed", G)), true)).

% the report, read off the model by the driver
#show shifted/4.
#show gained/3.
#show lost/3.
#show domesticGained/2.
#show domesticLost/2.

#program step(t).

% the surviving write: T1 wrote (V, Val) and nothing has touched V
% since — as of t, T1's mark still stands
causedAny(V, t) :- caused(V, _, t), needsJustification, not numVariable(V).
writer(V, Val, t, t) :- caused(V, Val, t), needsJustification, not numVariable(V).
writer(V, Val, T1, t) :- writer(V, Val, T1, t-1), not causedAny(V, t).

% causal link: the event at t reads a fact whose standing writer is T1,
% or leans on a resource an earlier event moved
supports(T1, t) :- occurs(A, t), precondition(A, V, Val),
                   writer(V, Val, T1, t-1).
supports(T1, t) :- occurs(A, t), numReads(A, V), numWrote(V, T1), T1 < t.

numWrote(V, t) :- needsJustification, occurs(A, t), numEffect(A, V, D), D != 0.
numWrote(V, t) :- needsJustification, occurs(A, t), numAssign(A, V, _).

#program check(t).

% ...and where every dyad stands when the window closes
endLevel(A, B, L) :- query(t), hasReport, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasReport, symTie(R), A < B,
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasReport, dirTie(R),
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).

% the net changes: each dyad's ladder shift over the story, and the
% ties it forged or cut
shifted(A, B, From, To) :- initLevel(A, B, From), endLevel(A, B, To),
                           From != To.
gained(R, A, B) :- endTie(R, A, B), not initTie(R, A, B).
lost(R, A, B)   :- query(t), hasReport, initTie(R, A, B),
                   not endTie(R, A, B).

% ...and where the street stands, per country
endDomestic(S, G) :- query(t), hasReport, domState(S),
    holds(variable((S, P, G)), value(variable((S, P, G)), true), t).
endDomestic("reformed", G) :- query(t), hasReport,
    holds(variable(("reformed", G)), value(variable(("reformed", G)), true), t).
domesticGained(S, G) :- endDomestic(S, G), not initDomestic(S, G).
domesticLost(S, G)   :- query(t), initDomestic(S, G),
                        not endDomestic(S, G).

% which net changes involve the focal country
focalShift(A, B, To) :- shifted(A, B, _, To), focalCountry(A).
focalShift(A, B, To) :- shifted(A, B, _, To), focalCountry(B).
focalGain(R, A, B)   :- gained(R, A, B), focalCountry(A).
focalGain(R, A, B)   :- gained(R, A, B), focalCountry(B).
focalLoss(R, A, B)   :- lost(R, A, B), focalCountry(A).
focalLoss(R, A, B)   :- lost(R, A, B), focalCountry(B).

% the countries the focal ladder ends shifted with
focalLadderMoved(B) :- focalShift(A, B, _), focalCountry(A).
focalLadderMoved(A) :- focalShift(A, B, _), focalCountry(B).

% opt-in: shift the focal ladder with as many countries as possible;
% this outranks everything below — the outcome pricing (priority 1,
% when its facts are present) and the surprise minimum (priority 0) —
% which then pick the most plausible telling among the widest stories
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.

% the focal country's standing with someone must be different at the end
focalMoved :- focalLadderMoved(_).
focalMoved :- focalGain(_, _, _).
focalMoved :- focalLoss(_, _, _).
:- query(t), hasFocal, not focalMoved.

% the goal marks: the end-state values that realize a net focal change
% (every mark has a writer — a net change is a departure from the
% opening state, so some event wrote its final value)
goalMark(variable((L, A, B)), value(variable((L, A, B)), true))  :- focalShift(A, B, L).
goalMark(variable((L, B, A)), value(variable((L, B, A)), true))  :- focalShift(A, B, L).
goalMark(variable((R, A, B)), value(variable((R, A, B)), true))  :- focalGain(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), true))  :- focalGain(R, A, B), symTie(R).
goalMark(variable((R, A, B)), value(variable((R, A, B)), false)) :- focalLoss(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), false)) :- focalLoss(R, A, B), symTie(R).

% justification: a beat whose surviving write is part of the answer,
% or one a later justified beat read from
justified(T)  :- query(t), writer(V, Val, T, t), goalMark(V, Val).
justified(T1) :- supports(T1, T2), justified(T2).

% every beat earns its place
:- query(t), hasFocal, acted(T), not justified(T).

%% ======================================================================
%% OUTCOME PRICING: the weekly outcome, priced by measured transitions.
%%
%% Inert without transitionCost/3 facts (the driver compiles them from
%% task.transition_record — week-over-week dyad-state transition
%% counts pooled by transition_stats.py). With them, every dyad's net
%% weekly outcome — its ladder transition (persistence is a transition
%% too) and each symmetric tie kept/lost/gained/none — is priced at
%% -100*log10 of its measured probability and MINIMIZED at priority 1,
%% above the beat-level surprise: the solver first picks the most
%% probable weekly outcome the world model can realize, then the most
%% plausible telling of it. Scenario.probability then decodes the
%% weekly outcome's probability; the telling's cost rides along one
%% level down. Directed ties (sanctions, aid) are curated, not
%% data-derived, so they carry no transition price. The facts imply
%% the report gate: the outcome is read off the same initLevel /
%% endLevel / initTie / endTie atoms the report derives.
%% ======================================================================

#program base.

#defined transitionCost/3.
#defined tieChangeCost/3.

hasOutcomePricing :- transitionCost(_, _, _).
hasReport :- hasOutcomePricing.

% every dyad, bound from the opening ladder (exactly one level holds
% per dyad by the domain invariant)
dyad(A, B) :- initLevel(A, B, _).

#program check(t).

% each dyad's ladder outcome: where it opened -> where it closed
outcomeCost("ladder", A, B, W) :- initLevel(A, B, From), endLevel(A, B, To),
                                  transitionCost(From, To, W).

% each dyad's symmetric-tie outcome (directed ties are unpriced)
tieOutcome(R, A, B, "kept")   :- dyad(A, B), symTie(R),
                                 initTie(R, A, B), endTie(R, A, B).
tieOutcome(R, A, B, "lost")   :- dyad(A, B), symTie(R),
                                 initTie(R, A, B), not endTie(R, A, B).
tieOutcome(R, A, B, "gained") :- dyad(A, B), symTie(R),
                                 not initTie(R, A, B), endTie(R, A, B).
tieOutcome(R, A, B, "none")   :- dyad(A, B), symTie(R),
                                 not initTie(R, A, B), not endTie(R, A, B).
outcomeCost(R, A, B, W) :- tieOutcome(R, A, B, C), tieChangeCost(R, C, W).

% the weekly outcome's probability outranks the telling's
#minimize { W@1, K, A, B : outcomeCost(K, A, B, W) }.

%% ======================================================================
%% STORY SHAPES: opt-in narrative constraints, selected by shape/1
%% facts (task.shapes, main.py's --shape; repeatable and composable).
%% Inert without them. A shape carves the admissible stories; the
%% surprise minimum (and the outcome pricing, when present) still
%% picks the most plausible telling WITHIN the shape:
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
%% ======================================================================

#program base.

#defined shape/1.
hasShape :- shape(_).

% shapes read the report vocabulary (initLevel/endLevel)
hasReport :- hasShape.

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
% justification machinery (writer/supports/justified, gated on
% needsJustification in the focal section)
goalMark(variable((L, A, B)), value(variable((L, A, B)), true))  :- shape("plot"), shifted(A, B, _, L).
goalMark(variable((L, B, A)), value(variable((L, B, A)), true))  :- shape("plot"), shifted(A, B, _, L).
goalMark(variable((R, A, B)), value(variable((R, A, B)), true))  :- shape("plot"), gained(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), true))  :- shape("plot"), gained(R, A, B), symTie(R).
goalMark(variable((R, A, B)), value(variable((R, A, B)), false)) :- shape("plot"), lost(R, A, B).
goalMark(variable((R, B, A)), value(variable((R, B, A)), false)) :- shape("plot"), lost(R, A, B), symTie(R).

% every beat earns its place in the plot
:- query(t), shape("plot"), acted(T), not justified(T).
