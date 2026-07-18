%% focal.lp — the "what about X?" question, and the justification
%% machinery it shares with shape("plot").
%%
%% WHAT IT DOES: with a named focalCountry/1 fact, the story
%% must leave the focal country's standing changed at the end — a
%% ladder shift, or a tie gained or lost, net of reversals. With an
%% electFocal fact instead (defaults.lp — the standing default), the
%% solver ELECTS the focal: exactly one country is chosen, and since
%% the objectives minimize surprise over that choice too, the elected
%% country is the one whose standing most plausibly changes this
%% window. Focal
%% stories are also JUSTIFIED: every beat writes part of the answer
%% or feeds a later justified beat through a causal link — relevance
%% is structural, not priced, so a beat the record makes nearly free
%% is still out if nothing needs it. And the goal defines done: a
%% justified story may rest on any justified beat (soundness.lp gates
%% its landmark endings on needsJustification).
%%
%% HOW: the justification core is writer/supports/justified —
%% writer(V, Val, T1, t) says T1's write of (V, Val) still stands at
%% t; supports(T1, T2) says the event at T2 read T1's standing write
%% as a precondition, or leaned on a numeric resource T1 moved;
%% justified closes the chain from the goal marks backwards. The goal
%% marks here are the end-state values realizing a net FOCAL change;
%% shapes.lp contributes the generalized marks for shape("plot"), and
%% both feed the same justified/1.
%%
%% OBJECTIVE: breadthBonus (defaults.lp — the standing default)
%% trades the BREADTH of the focal ladder's movement against
%% plausibility at a fixed rate: each distinct country the focal
%% ladder ends shifted with earns W surprise back at priority 0, so
%% wide weeks win only when the record supports the widening. The
%% legacy maximizeLadderShifts fact instead puts breadth at
%% priority 2, the top of the stack — lexicographic: maximize the
%% shifts, then let outcome pricing (@1, when present) and the
%% surprise minimum (@0) pick the telling among the widest stories.
%%
%% REQUIRES: the report vocabulary from report.lp (shifted/gained/
%% lost are what "standing changed" means); acted from pacing.lp;
%% caused/precondition/numPrecondition/numEffect/numAssign from the
%% base encoding; has/2 (typed objects) for the election choice.
%% ENABLED BY: focalCountry/1 or electFocal; inert without them
%% (needsJustification also fires for shape("plot") — shapes.lp).

#program base.

#defined focalCountry/1.
#defined maximizeLadderShifts/0.
#defined breadthBonus/1.
#defined electFocal/0.
hasFocal :- focalCountry(_).

% the solver may elect the protagonist itself (electFocal, the
% standing default): exactly one country becomes focal, and the
% objectives decide which — the country whose standing most plausibly
% changes this window. Every downstream focal rule (constraint,
% justification, report, breadth) applies to the elected country
% unchanged; a named focalCountry fact satisfies the choice, so
% naming beats electing.
1 { focalCountry(C) : has(C, type("country")) } 1 :- electFocal.
% shown in the task's dash spelling (@pddl, soundness.lp); the atom
% itself keeps the compiled spelling for the joins below
#show focalCountry(@pddl(C)) : focalCountry(C).

% a focal question always carries its report
hasReport :- hasFocal.

% the justification machinery runs for a focal question and for
% shape("plot") — shapes.lp adds its own needsJustification rule
needsJustification :- hasFocal.

% the numeric fluents each action reads (either comparison side)
numReads(A, V) :- needsJustification, numPrecondition(A, _, expr(V, _), _), V != none.
numReads(A, V) :- needsJustification, numPrecondition(A, _, _, expr(V, _)), V != none.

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

% opt-in, legacy: shift the focal ladder with as many countries as
% possible; this outranks everything below — the outcome pricing
% (priority 1, when its facts are present) and the surprise minimum
% (priority 0) — which then pick the most plausible telling among
% the widest stories
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.

% breadth as an exchange rate (the standing default — defaults.lp):
% each distinct country the focal ladder ends shifted with earns W
% surprise back at the SAME level the telling pays, so wider stories
% win exactly when their widening beats price under the bonus —
% plausibility can veto drama. Outcome pricing (@1, when present)
% outranks the bonus: a forecast's outcome is not distorted by a
% storytelling preference. The legacy lexicographic fact, when
% present, takes over and disables the bonus (no double counting).
% NOTE: the bonus can push the model cost negative on wide cheap
% weeks — Scenario.probability clamps at 1; with a bonus active the
% decoded number is a conviction score, not a pure likelihood (the
% same caveat as utility.lp's irrationality pricing)
#minimize { -W@0, C, "breadth" : focalLadderMoved(C), breadthBonus(W),
            not maximizeLadderShifts }.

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
% or one a later justified beat read from (shared with shape("plot"),
% whose goal marks arrive from shapes.lp)
justified(T)  :- query(t), writer(V, Val, T, t), goalMark(V, Val).
justified(T1) :- supports(T1, T2), justified(T2).

% every beat earns its place
:- query(t), hasFocal, acted(T), not justified(T).
