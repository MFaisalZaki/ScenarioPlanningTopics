%% Realism pricing — actor- and dyad-aware costs for war events, layered
%% on plausibility.lp's situational penalties (same single priority level;
%% comparable weights: flip-flop 1 ... backwards-aid 4).
%%
%% Fixes the flat-frontier artifact where a cold-start great-power war
%% enumerates at cost 0: a war event now pays for the diplomatic distance
%% the dyad covered (cold-start gradient), for a status-quo initiator, for
%% war between two major powers (deterrence), for attacking a standing
%% trading partner, and — when the driver injects gdeltGold/3 facts from
%% the grounding's statistics sidecar — for dyads whose observed event
%% signal runs cooperative-warm. Penalties are pen(Tag, Weight) atoms
%% feeding plausibility.lp's shared #minimize (see there for why); they
%% never change what counts as a distinct behaviour class, only how
%% plausible its best telling is.

%% ---- initial-state probes (symmetric relations: match either order) ---

init0(N, A, B) :- initialState(variable((N, A, B)), value(variable((N, A, B)), true)).
init0(N, A, B) :- initialState(variable((N, B, A)), value(variable((N, B, A)), true)).

major0(C) :- initialState(variable(("major_power", C)), value(variable(("major_power", C)), true)).
revis0(C) :- initialState(variable(("revisionist", C)), value(variable(("revisionist", C)), true)).

%% ---- war events (arities cover the or-branch compiled variants) -------

warBase("attack"). warBase("strike"). warBase("join_war").
warAt(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), warBase(B).
warAt(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), warBase(B).
warAt(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), warBase(B).

initBase("attack"). initBase("strike").
initWarAt(S, R, T) :- occurs(action((N, S, R)), T),       baseOf(N, B), initBase(B).
initWarAt(S, R, T) :- occurs(action((N, S, R, _)), T),    baseOf(N, B), initBase(B).
initWarAt(S, R, T) :- occurs(action((N, S, R, _, _)), T), baseOf(N, B), initBase(B).

%% ---- cold-start gradient (3 per missing rung) --------------------------
%% War on a dyad is priced by the ladder it had to climb from the initial
%% state: opened hostile/at-war +0, opened tense +3, opened neutral +6.

hot0(A, B)  :- init0("hostile", A, B).
hot0(A, B)  :- init0("in_conflict", A, B).
warm0(A, B) :- init0("tense", A, B).

pen((cold, S, R, T), 3) :- warAt(S, R, T), not hot0(S, R), warm0(S, R).
pen((cold, S, R, T), 6) :- warAt(S, R, T), not hot0(S, R), not warm0(S, R).

%% ---- who starts wars (2) -----------------------------------------------
%% attack/strike by a status-quo power; joining an ally's standing war is
%% defensive and exempt.

pen((sq, S, R, T), 2) :- initWarAt(S, R, T), not revis0(S).

%% ---- great-power deterrence (8) ----------------------------------------

pen((mm, S, R, T), 8) :- warAt(S, R, T), major0(S), major0(R).

%% ---- economic entanglement (2) -----------------------------------------
%% War against a standing trading partner (the severing is priced, not
%% just narrated).

pen((tp, S, R, T), 2) :- warAt(S, R, T), init0("partners", S, R).

%% ---- observed dyad heat (2) --------------------------------------------
%% gdeltGold(a, b, G) carries round(10 * mean Goldstein) from the grounding
%% sidecar (driver-injected; absent on toy/snapshot runs). A dyad whose
%% event signal leans cooperative (mean >= +1.0) pays extra to end in war.

#defined gdeltGold/3.
gold(A, B, G) :- gdeltGold(A, B, G).
gold(A, B, G) :- gdeltGold(B, A, G).

pen((gw, S, R, T), 2) :- warAt(S, R, T), gold(S, R, G), G >= 10.

#defined initialState/2.
#defined baseOf/2.
