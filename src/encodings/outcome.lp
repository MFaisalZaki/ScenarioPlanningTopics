%% outcome: the single most plausible sound story of the window.
%%
%% Bare-minimum scenario generation, on top of scenario-core.lp's
%% pacing (at most one event per beat; a story may end before the
%% horizon — fewer beats multiply fewer probabilities, so the most
%% plausible outcome is often one that settles early). The rules here
%% do two jobs:
%%
%%   SOUNDNESS — the story is one causally connected plot that moves
%%   forward and ends at a resting point: every event after the first
%%   involves an actor already in the cast or reads a fact an earlier
%%   event wrote; every beat changes the world; no beat erases
%%   everything its predecessor did; a story that stops early must
%%   stop at a LANDMARK (a stabilizing move, or a punchline that is
%%   itself the end state) — an open thread at the horizon is a
%%   legitimate cliffhanger, the window simply ended.
%%
%%   PLAUSIBILITY — the observed GDELT record enters as integer
%%   surprise weights (eventCost/4: -100 * log10 of each event class's
%%   smoothed share on each acting pair, compiled by the generator).
%%   No single beat may be wildly against the record (surpriseMax),
%%   and total surprise is MINIMIZED: the optimal model is the most
%%   plausible story the world model admits, at whatever length.

#script (python)
import re
from clingo.symbol import String

def base(name):
    """Fold a compiled action-variant name back to the lifted name:
    the disjunctive-conditions remover splits or-preconditions into
    "name_0", "name_1", ... variants."""
    return String(re.sub(r'_[0-9]+$', '', name.string))
#end.

#program base.

#defined eventCost/4.
#defined surpriseMax/1.

% resting points a story may end on before the horizon:
% stabilizing moves — the situation settles...
landmark("ceasefire"). landmark("negotiate"). landmark("deescalate").
landmark("concede").   landmark("crackdown"). landmark("demobilize").
landmark("lift_sanctions"). landmark("recover"). landmark("forge_ties").
% ...and punchline moves — the event is itself the end state
landmark("attack"). landmark("strike"). landmark("join_war").
landmark("impose_sanctions"). landmark("sanction_dependent").
landmark("sanction_supplier").

% compiled name -> lifted name, derived from the action rules the task
% facts introduce (eventCost is keyed by the lifted vocabulary)
actionName(N) :- action(action((N, _))).
actionName(N) :- action(action((N, _, _))).
actionName(N) :- action(action((N, _, _, _))).
actionName(N) :- action(action((N, _, _, _, _))).
actionBase(N, @base(N)) :- actionName(N).

% explicit-true tracking starts at the opening state
trueAt(V, 0) :- holds(V, value(V, true), 0).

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
% landmark (stories that run to the horizon never trigger this). With
% a focal country the goal defines done — a story may rest once every
% beat is justified toward the focal change (focal-shift.lp) — so
% landmarks govern only the open-ended telling
:- stopped(t), acted(t-1), eventName(t-1, N), actionBase(N, B),
   not landmark(B), not hasFocal.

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

% no beat may be wildly against the observed record
:- stepCost(t, W), surpriseMax(M), W > M.

% the most plausible story wins
#minimize { W, t : stepCost(t, W) }.
