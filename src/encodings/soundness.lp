%% soundness: a scenario is one causally connected story that moves
%% forward and ends at a resting point.
%%
%% The disciplines here are the formal reading of how professional
%% scenario writers work (Schwartz, van der Heijden, Shell practice):
%%   1. INTERNAL CONSISTENCY — every event after the first is connected
%%      to the story so far: it involves an actor already in the cast,
%%      or it reads a fact an earlier event wrote. One plot, no
%%      unrelated side-plots.
%%   2. FORWARD MOTION — every beat changes the world (no vacuous
%%      steps: re-opening open talks is not an event), and no beat is
%%      VACATED by its successor: the next event may not erase every
%%      mark this one left (mobilize -> demobilize, consult ->
%%      threaten, negotiate -> demand on the same pair). Reversals are
%%      real, but they need an intervening beat to mean something —
%%      note demand -> threaten survives (neutral stays deleted): the
%%      ladder climbs, nothing is erased.
%%   3. LANDMARK ENDINGS — a story that stops before the horizon must
%%      stop at a resting point: a stabilizing move (ceasefire,
%%      negotiate, concede, ...) or a punchline that IS the end state
%%      (war entry, a sanctions cutoff). Transitional beats (talks
%%      opened, forces mobilized, an offensive) cannot close a story
%%      early — an open thread at the HORIZON is a legitimate
%%      cliffhanger, the window simply ended.
%%
%% Requires scenario-core.lp (acted/stopped). Everything matches the
%% encoder's term shapes: events are occurs(action((Name, Params...)), t)
%% with 1..4 parameters.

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

% compiled name -> lifted name, derived from the action rules the task
% facts introduce (the name lists below and in plausibility.lp /
% dimensions.lp are written against the lifted vocabulary)
actionName(N) :- action(action((N, _))).
actionName(N) :- action(action((N, _, _))).
actionName(N) :- action(action((N, _, _, _))).
actionName(N) :- action(action((N, _, _, _, _))).
actionBase(N, @base(N)) :- actionName(N).

% stabilizing moves: the situation settles
landmark("ceasefire"). landmark("negotiate"). landmark("deescalate").
landmark("concede").   landmark("crackdown"). landmark("demobilize").
landmark("lift_sanctions"). landmark("recover"). landmark("forge_ties").
% punchline moves: the event is itself the end state
landmark("attack"). landmark("strike"). landmark("join_war").
landmark("impose_sanctions"). landmark("sanction_dependent").
landmark("sanction_supplier").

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

% --- 1. internal consistency ------------------------------------------

% the story's cast: everyone an event has involved so far
castBefore(C, t) :- involves(t-1, C).
castBefore(C, t) :- castBefore(C, t-1).

% the story's causal memory: every fact an event has made true so far
wroteBefore(V, Val, t) :- caused(V, Val, t-1).
wroteBefore(V, Val, t) :- wroteBefore(V, Val, t-1).

connected(t) :- involves(t, C), castBefore(C, t).
connected(t) :- occurs(A, t), precondition(A, V, Val), wroteBefore(V, Val, t).

:- acted(t), t > 1, not connected(t).

% --- 2. forward motion -------------------------------------------------

% boolean value flips. The base encoding represents false implicitly
% until a fact is first made false, so flips are detected against
% explicit-true tracking, not against holds at t-1. Numerics are
% cumulative marks, not reversals — recover after a costly move is
% legitimate.
flippedTo(V, true, t)  :- caused(V, value(V, true), t), not trueAt(V, t-1),
                          not numVariable(V).
flippedTo(V, false, t) :- caused(V, value(V, false), t), trueAt(V, t-1).
trueAt(V, t) :- holds(V, value(V, true), t).

someMark(t)   :- flippedTo(_, _, t).
numChanged(t) :- occurs(A, t), numEffect(A, _, D), D != 0.
numChanged(t) :- occurs(A, t), numAssign(A, _, _).

% no vacuous beats: an event must change the world
:- acted(t), not someMark(t), not numChanged(t).

% no vacated beats: the next event may not erase EVERY mark its
% predecessor left — reversals need an intervening beat. (A repeat
% flip of the same fact is always the erasing direction: flipping to
% X requires the fact to currently be the opposite of X.)
flippedBack(V, t) :- flippedTo(V, _, t-1), flippedTo(V, _, t).
survivorOf(t-1)  :- flippedTo(V, _, t-1), not flippedBack(V, t).
:- acted(t), someMark(t-1), not survivorOf(t-1).

% --- 3. landmark endings ------------------------------------------------

% the first quiet beat closes the story: its final event must be a
% landmark (stories that run to the horizon never trigger this)
:- stopped(t), acted(t-1), eventName(t-1, N), actionBase(N, B),
   not landmark(B).

% no story ends mid-protest: an unanswered protest is a hanging thread
% (crackdown, concessions or a diversionary dispute must answer it —
% at the horizon the window may close on it, that is a cliffhanger)
:- stopped(t), acted(t-1),
   holds(variable(("protesting", P, G)), value(variable(("protesting", P, G)), true), t-1).
