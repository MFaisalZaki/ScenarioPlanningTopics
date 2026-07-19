%% soundness.lp — the story is one causally connected plot.
%%
%% WHAT IT DOES: separates stories from mere event sequences. Every
%% event after the first involves an actor already in the cast or
%% reads a fact an earlier event wrote; every beat changes the world;
%% no beat erases everything its predecessor did; no beat repeats its
%% predecessor and no event is told more than twice; and a story that
%% stops early must stop on a LANDMARK — a stabilizing move or a
%% punchline that is itself the end state. An open thread at the
%% horizon is a legitimate cliffhanger: the window simply ended.
%%
%% HOW: the rules read the compiled vocabulary — `occurs` (the event),
%% `caused` (what it wrote), `holds` (world state) — and project the
%% event's shape by action arity (eventName/involves). The embedded
%% Python helpers fold compiled or-branch variant names ("name_0",
%% "name_1") back to the lifted action name that landmark facts and
%% the weight table use (@base), and spell the dash/underscore
%% boundary between the task vocabulary and the encoding: @q turns a
%% task name into the encoding's spelling (the driver wraps every
%% task-vocabulary value in its fact dump with it), @pddl turns a
%% shown value back (the report vocabulary goes out through it). The closed-world rule at the bottom of the
%% base part is load-bearing: the base encoding initializes holds/3
%% from initialState/2 alone and the compiler leaves negative
%% preconditions "on the runtime path", so a boolean fluent never
%% true at the opening must hold false explicitly or every
%% (not (fluent ...)) precondition on it is unsatisfiable at beat 1
%% (inertia then carries the false forward).
%%
%% REQUIRES: acted/stopped from pacing.lp; needsJustification from
%% focal.lp / shapes.lp (under justification the goal defines done,
%% so the landmark gate stands down); costPair from realism.lp (the
%% provoked-concession gate); the compiled task vocabulary.
%% PROVIDES: eventName/2, involves/2, actionBase/2, trueAt/2 — read
%% by realism.lp and the report/justification files — and the
%% script functions @q / @pddl, the spelling boundary used by the
%% driver's fact dump and the shown report vocabulary (report.lp,
%% focal.lp, utility.lp).
%% Always active (no enabling fact).

#script (python)
import re
from clingo.symbol import String, SymbolType

def base(name):
    """Fold a compiled action-variant name back to the lifted name:
    the disjunctive-conditions remover splits or-preconditions into
    "name_0", "name_1", ... variants."""
    return String(re.sub(r'_[0-9]+$', '', name.string))

def q(name):
    """A task name as the encoding spells it: dashes to underscores.
    The driver dumps every task-vocabulary value wrapped in @q, so
    its facts join the compiled task facts by spelling."""
    return String(name.string.replace('-', '_'))

def pddl(term):
    """constant("united_states") or "in_conflict" back to the task
    vocabulary: united-states, in-conflict. The shown report atoms
    (change/focalCountry/utilityShift) go out through @pddl, so the
    driver reads them verbatim."""
    s = (term.string if term.type == SymbolType.String
         else term.arguments[0].string)
    return String(s.replace('_', '-'))

def main(prg):
    """CLI entry, so a dumped program is directly runnable (`clingo
    sandbox/<date>.lp`): reproduce the driver's multi-shot protocol —
    ground base + step(1..horizon) + check(horizon), horizon being
    the dump's #const, raise the query external, solve. The driver
    itself never calls this (the clingo API only runs main under the
    clingo application)."""
    from clingo import Function, Number
    h = prg.get_const('horizon').number
    prg.ground([('base', []), ('check', [Number(h)])]
               + [('step', [Number(t)]) for t in range(1, h + 1)])
    prg.assign_external(Function('query', [Number(h)]), True)
    prg.solve()
#end.

#program base.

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
% the v13 loop-closers: a surrender, a crushed uprising, an amnesty,
% an aid cutoff, a walk-out or relief-for-reform is an ending;
% condemn-aggression is an opener, deliberately absent
landmark("surrender"). landmark("crush_uprising").
landmark("ease_repression"). landmark("cut_aid").
landmark("reject_mediation"). landmark("reward_reform").
% the v14 stakes: an occupation is a punchline, a withdrawal a
% resting point, a rollback of reforms a punchline cliffhanger
landmark("occupy"). landmark("withdraw"). landmark("backslide").
% the v15 resolutions: a reconquest is a punchline, relief-with-
% de-escalation and a bought peace are resting points; summit is an
% opener and the occupier's squeeze a continuation — neither ends
landmark("liberate"). landmark("deescalate_relief").
landmark("concede_demand").

% the moves that PRESS a country — what a concession answers.
% concede-demand is a response event: told without its stimulus it
% reads as capitulation from nowhere (and the breadth objective's
% cheapest normalization scaffold). The week's record may well
% support the pressure (it usually does) — but the story must SHOW
% it: no payoff without setup
pressing("demand"). pressing("threaten"). pressing("impose_sanctions").
pressing("sanction_dependent"). pressing("sanction_supplier").
pressing("expel_diplomats"). pressing("cut_aid").
pressing("attack"). pressing("strike"). pressing("offensive").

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

% --- one connected plot -------------------------------------------------

castBefore(C, t) :- involves(t-1, C).
castBefore(C, t) :- castBefore(C, t-1).

wroteBefore(V, Val, t) :- caused(V, Val, t-1).
wroteBefore(V, Val, t) :- wroteBefore(V, Val, t-1).

connected(t) :- involves(t, C), castBefore(C, t).
connected(t) :- occurs(A, t), precondition(A, V, Val), wroteBefore(V, Val, t).

:- acted(t), t > 1, not connected(t).

% --- forward motion -----------------------------------------------------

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

% --- landmark endings ---------------------------------------------------

% the first quiet beat closes the story: its final event must be a
% landmark (stories that run to the horizon never trigger this). Under
% justification — a focal question, or shape("plot") — the goal
% defines done: a story may rest once every beat is justified toward
% its changes, so landmarks govern only the unjustified telling.
% Under allowLulls quiet no longer marks the end — the lull-aware
% ending rules in the check part take over
:- stopped(t), acted(t-1), eventName(t-1, N), actionBase(N, B),
   not landmark(B), not needsJustification, not allowLulls.

% no story ends mid-protest: an unanswered protest is a hanging thread
:- stopped(t), acted(t-1), not allowLulls,
   holds(variable(("protesting", P, G)), value(variable(("protesting", P, G)), true), t-1).

% --- narrative repetition -----------------------------------------------

% --- provoked concessions ---------------------------------------------

% who has pressed whom so far, cumulative (costPair orients every
% arity initiator-first — realism.lp)
pressedBy(S, T, t) :- eventName(t, N), actionBase(N, B), pressing(B),
                      costPair(t, T, S).
pressedBy(S, T, t) :- pressedBy(S, T, t-1).

% a concession answers TOLD pressure: S buying peace with T needs T
% to have pressed S earlier in the story
:- eventName(t, N), actionBase(N, "concede_demand"), costPair(t, S, T),
   not pressedBy(S, T, t-1).

% no beat repeats its predecessor: the same event twice in a row is a
% continuation, not a development — something must happen in between.
% (Identity is the compiled ground action; or-branch variants of one
% action count separately — close enough in practice.) Boolean-only
% repeats were already vacuous; this reins in the numeric-effect
% actions (offensive, recover, provide-aid) the vacuity check exempts
:- occurs(A, t), occurs(A, t-1).

#program check(t).

% ...and repeated tellings of the same event are padding, not plot:
% the cap scales with the window — two tellings up to horizon 11
% (bit-for-bit the old rule), one more for every four beats beyond
% (t here IS the horizon: check(t) grounds at query time)
repCap(2)   :- query(t), t/4 <= 2.
repCap(t/4) :- query(t), t/4 > 2.
:- query(t), action(A), repCap(C),
   C + 1 <= #count { T : occurs(A, T), T = 1..t }.

% --- endings across lulls -----------------------------------------------

% under lulls quiet no longer marks the end: the story ends at its
% LAST event, and only that ending answers to the landmark gate — an
% interior lull is a pause, not a resting point. A story whose last
% event sits at the horizon is still a legitimate cliffhanger (T < t)
actedAfter(T) :- query(t), allowLulls, acted(T2), T = 1..t, T2 > T.
lastActed(T)  :- query(t), allowLulls, acted(T), not actedAfter(T).

:- query(t), allowLulls, lastActed(T), T < t, eventName(T, N),
   actionBase(N, B), not landmark(B), not needsJustification.

% ...and no story ENDS mid-protest — though a lull may pause one
:- query(t), allowLulls, lastActed(T), T < t,
   holds(variable(("protesting", P, G)), value(variable(("protesting", P, G)), true), T).
