%% plausibility: price the implausible, never forbid it.
%%
%% The intelligence-analysis discipline: every step of a scenario needs
%% a driver — a "what would have to be true". Steps the domain
%% mechanics allow but current signals argue against are PRICED as
%% penalty(reason, step, weight) atoms and left in the model: analysts
%% want plausible surprises, so the driver ranks stories by likelihood
%% MINUS penalties instead of the solver optimizing surprise away.
%%
%% Signals come from the grounding: pass task.gdelt_heat via
%% extra_facts to supply gdeltGold(A, B, Heat) — round(10 * mean
%% Goldstein) over the observed window for each dyad with enough
%% events. No heat facts, no signal penalties; the structural prices
%% (mid-war stand-down, uphill aid, redundant packages) still apply.
%%
%% Requires scenario-core.lp and soundness.lp (acted, eventName) and
%% the driver's actionBase/2 facts.

#program base.

#defined gdeltGold/3.
#show penalty/3.

pairGold(A, B, G) :- gdeltGold(A, B, G).
pairGold(B, A, G) :- gdeltGold(A, B, G).
hasGold(A, B)     :- pairGold(A, B, _).
hasGoldData       :- gdeltGold(_, _, _).

escalatoryBase("demand").  escalatoryBase("threaten").
escalatoryBase("divert").  escalatoryBase("back_ally").
escalatoryBase("attack").  escalatoryBase("strike").
escalatoryBase("join_war").
escalatoryBase("impose_sanctions"). escalatoryBase("sanction_dependent").
escalatoryBase("sanction_supplier").

sanctionBase("impose_sanctions"). sanctionBase("sanction_dependent").
sanctionBase("sanction_supplier").

friendlyBase("provide_aid"). friendlyBase("forge_ties").

alliedInit(A, B) :- initialState(variable(("allied", A, B)),
                                 value(variable(("allied", A, B)), true)).

atWar(C, 0)        :- atWarWith(C, D, 0).
atWarWith(C, D, 0) :- holds(variable(("in_conflict", C, D)),
                            value(variable(("in_conflict", C, D)), true), 0).

#program step(t).

% the acting pair of a dyadic event: initiator, principal counterparty
actingPair(t, A, B) :- occurs(action((_, A, B)), t).
actingPair(t, A, B) :- occurs(action((_, A, B, _)), t).
actingPair(t, A, B) :- occurs(action((_, A, B, _, _)), t).

atWar(C, t)        :- atWarWith(C, D, t).
atWarWith(C, D, t) :- holds(variable(("in_conflict", C, D)),
                            value(variable(("in_conflict", C, D)), true), t).

% escalating against the observed signal: the window shows this dyad
% clearly friendly (mean Goldstein > +0.5)
penalty(against_signal, t, 2) :-
    eventName(t, N), actionBase(N, B), escalatoryBase(B),
    actingPair(t, A, C), pairGold(A, C, G), G > 5.

% escalating on a dyad the window never showed interacting (only
% meaningful when the grounding supplied signal data at all)
penalty(cold_dyad, t, 1) :-
    eventName(t, N), actionBase(N, B), escalatoryBase(B),
    actingPair(t, A, C), not hasGold(A, C), hasGoldData,
    has(A, type("country")), has(C, type("country")).

% standing down while your war still burns (the domain leaves this
% legal by design — the standing mechanics-vs-pricing idiom)
penalty(midwar_standdown, t, 3) :-
    eventName(t, N), actionBase(N, "demobilize"),
    occurs(action((N, C)), t), atWar(C, t-1).

% aid flowing uphill: propping up a country at least as strong as
% yourself, without an alliance to explain the patronage
penalty(uphill_aid, t, 3) :-
    eventName(t, N), actionBase(N, "provide_aid"),
    actingPair(t, S, R),
    numval(variable(("economy", S)), XS, t-1),
    numval(variable(("economy", R)), XR, t-1),
    XR >= XS, not alliedInit(S, R).

% befriending the enemy's ally: extending aid or forging ties toward a
% country allied to someone you are at war with — legal on the ladder
% (the dyad itself may be neutral), absurd as statecraft
penalty(enemy_ally_embrace, t, 3) :-
    eventName(t, N), actionBase(N, B), friendlyBase(B),
    actingPair(t, S, R),
    alliedInit(R, E), atWarWith(S, E, t-1).

% a fresh package on a dyad already under one's sanctions: real
% (sanction waves exist) but weakly informative
penalty(redundant_package, t, 1) :-
    eventName(t, N), actionBase(N, B), sanctionBase(B),
    actingPair(t, S, R),
    holds(variable(("sanctions", S, R)),
          value(variable(("sanctions", S, R)), true), t-1).
