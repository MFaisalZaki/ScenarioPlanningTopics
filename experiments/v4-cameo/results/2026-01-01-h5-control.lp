%% Complete logic program of polyscene [topic: cameo] (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the runtime.lp section grounds base, step(1..horizon),
%% check(horizon), raises the query(horizon) external and solves the full
%% horizon in one shot — the same solve the driver runs. Without a clingo binary, the pip
%% wheel runs it too: python -c "from clingo.script import enable_python; \
%%   enable_python(); from clingo.application import *; \
%%   clingo_main(Application(), ['<this file>'])"
#const horizon=5.

%% ------- task facts (compiled by ASPPlanner) -------
action(action(("answer_appeal",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("appeal_for_support",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, T != ADV, S != ADV.
action(action(("arm_ally",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, T != ADV, S != ADV.
action(action(("arm_partner",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, T != ADV, S != ADV.
action(action(("atrocity",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("attack",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("back_ally",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")).
action(action(("backslide",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("ceasefire",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("concede",G,P))) :- has(G, type("country")), has(P, type("group")).
action(action(("concede_demand",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("concede_under_duress",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("condemn",S,G,P))) :- has(S, type("country")), has(G, type("country")), has(P, type("group")).
action(action(("condemn_aggression",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")).
action(action(("consult",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("counter_sanctions",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("covert_op",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("crackdown",G,P))) :- has(G, type("country")), has(P, type("group")).
action(action(("crush_uprising",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("cut_aid",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("cut_ties",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("deescalate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("deescalate_relief",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("defect_to",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("demand",S,T))) :- has(S, type("country")), has(T, type("country")), S != T, initialState(variable(("revisionist",S)), value(variable(("revisionist",S)), true)).
action(action(("demobilize",A,T))) :- has(A, type("country")), has(T, type("country")), A != T.
action(action(("divert",G,T,P))) :- has(G, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("ease_repression",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("expel_diplomats",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("exploit_occupation",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("forge_ties",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("form_alliance",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("government_falls",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("impose_sanctions",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("join_war",X,S,T,P))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")), has(P, type("group")), X != S, initialState(variable(("population_of",P,S)), value(variable(("population_of",P,S)), true)).
action(action(("liberate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("lift_sanctions",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("mediate",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_conflict",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mobilize",A,T))) :- has(A, type("country")), has(T, type("country")), A != T.
action(action(("negotiate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("occupy",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("offensive",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("open_investigation",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")), X != S, X != T, S != T.
action(action(("press_demands",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("promise_reforms",G,P))) :- has(G, type("country")), has(P, type("group")).
action(action(("protest",P,G))) :- has(P, type("group")), has(G, type("country")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("provide_aid",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("recover",C))) :- has(C, type("country")).
action(action(("reject_mediation",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("renounce_alliance",A,B))) :- has(A, type("country")), has(B, type("country")), A != B.
action(action(("reward_reform",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("rise_up",P,G))) :- has(P, type("group")), has(G, type("country")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("sanction_dependent",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)), initialState(variable(("dependent",T,S)), value(variable(("dependent",T,S)), true)).
action(action(("sanction_supplier",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)), initialState(variable(("dependent",S,T)), value(variable(("dependent",S,T)), true)).
action(action(("skirmish",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("strike",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("strike_reach",S)), value(variable(("strike_reach",S)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("summit",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("surrender",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("sustain_ally",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, S != ADV, T != ADV.
action(action(("targeted_sanctions",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("threaten",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("withdraw",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("withdraw_relief",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("yield_to_pressure",G,T,P))) :- has(G, type("country")), has(T, type("country")), has(P, type("group")), G != T, initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
boolean(false).
boolean(true).
constant(constant("china")).
constant(constant("china_pop")).
constant(constant("iran")).
constant(constant("iran_pop")).
constant(constant("israel")).
constant(constant("israel_pop")).
constant(constant("russia")).
constant(constant("russia_pop")).
constant(constant("ukraine")).
constant(constant("ukraine_pop")).
constant(constant("united_states")).
constant(constant("united_states_pop")).
has(constant("china"), type("country")).
has(constant("china_pop"), type("group")).
has(constant("iran"), type("country")).
has(constant("iran_pop"), type("group")).
has(constant("israel"), type("country")).
has(constant("israel_pop"), type("group")).
has(constant("russia"), type("country")).
has(constant("russia_pop"), type("group")).
has(constant("ukraine"), type("country")).
has(constant("ukraine_pop"), type("group")).
has(constant("united_states"), type("country")).
has(constant("united_states_pop"), type("group")).
initialState(variable(("adjacent",constant("china"),constant("russia"))), value(variable(("adjacent",constant("china"),constant("russia"))), true)).
initialState(variable(("adjacent",constant("russia"),constant("china"))), value(variable(("adjacent",constant("russia"),constant("china"))), true)).
initialState(variable(("adjacent",constant("russia"),constant("ukraine"))), value(variable(("adjacent",constant("russia"),constant("ukraine"))), true)).
initialState(variable(("adjacent",constant("ukraine"),constant("russia"))), value(variable(("adjacent",constant("ukraine"),constant("russia"))), true)).
initialState(variable(("allied",constant("china"),constant("china"))), value(variable(("allied",constant("china"),constant("china"))), false)).
initialState(variable(("allied",constant("china"),constant("iran"))), value(variable(("allied",constant("china"),constant("iran"))), false)).
initialState(variable(("allied",constant("china"),constant("israel"))), value(variable(("allied",constant("china"),constant("israel"))), false)).
initialState(variable(("allied",constant("china"),constant("russia"))), value(variable(("allied",constant("china"),constant("russia"))), false)).
initialState(variable(("allied",constant("china"),constant("ukraine"))), value(variable(("allied",constant("china"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("china"),constant("united_states"))), value(variable(("allied",constant("china"),constant("united_states"))), false)).
initialState(variable(("allied",constant("iran"),constant("china"))), value(variable(("allied",constant("iran"),constant("china"))), false)).
initialState(variable(("allied",constant("iran"),constant("iran"))), value(variable(("allied",constant("iran"),constant("iran"))), false)).
initialState(variable(("allied",constant("iran"),constant("israel"))), value(variable(("allied",constant("iran"),constant("israel"))), false)).
initialState(variable(("allied",constant("iran"),constant("russia"))), value(variable(("allied",constant("iran"),constant("russia"))), false)).
initialState(variable(("allied",constant("iran"),constant("ukraine"))), value(variable(("allied",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("iran"),constant("united_states"))), value(variable(("allied",constant("iran"),constant("united_states"))), false)).
initialState(variable(("allied",constant("israel"),constant("china"))), value(variable(("allied",constant("israel"),constant("china"))), false)).
initialState(variable(("allied",constant("israel"),constant("iran"))), value(variable(("allied",constant("israel"),constant("iran"))), false)).
initialState(variable(("allied",constant("israel"),constant("israel"))), value(variable(("allied",constant("israel"),constant("israel"))), false)).
initialState(variable(("allied",constant("israel"),constant("russia"))), value(variable(("allied",constant("israel"),constant("russia"))), false)).
initialState(variable(("allied",constant("israel"),constant("ukraine"))), value(variable(("allied",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("israel"),constant("united_states"))), value(variable(("allied",constant("israel"),constant("united_states"))), true)).
initialState(variable(("allied",constant("russia"),constant("china"))), value(variable(("allied",constant("russia"),constant("china"))), false)).
initialState(variable(("allied",constant("russia"),constant("iran"))), value(variable(("allied",constant("russia"),constant("iran"))), false)).
initialState(variable(("allied",constant("russia"),constant("israel"))), value(variable(("allied",constant("russia"),constant("israel"))), false)).
initialState(variable(("allied",constant("russia"),constant("russia"))), value(variable(("allied",constant("russia"),constant("russia"))), false)).
initialState(variable(("allied",constant("russia"),constant("ukraine"))), value(variable(("allied",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("russia"),constant("united_states"))), value(variable(("allied",constant("russia"),constant("united_states"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("china"))), value(variable(("allied",constant("ukraine"),constant("china"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("iran"))), value(variable(("allied",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("israel"))), value(variable(("allied",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("russia"))), value(variable(("allied",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("ukraine"))), value(variable(("allied",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("ukraine"),constant("united_states"))), value(variable(("allied",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("allied",constant("united_states"),constant("china"))), value(variable(("allied",constant("united_states"),constant("china"))), false)).
initialState(variable(("allied",constant("united_states"),constant("iran"))), value(variable(("allied",constant("united_states"),constant("iran"))), false)).
initialState(variable(("allied",constant("united_states"),constant("israel"))), value(variable(("allied",constant("united_states"),constant("israel"))), true)).
initialState(variable(("allied",constant("united_states"),constant("russia"))), value(variable(("allied",constant("united_states"),constant("russia"))), false)).
initialState(variable(("allied",constant("united_states"),constant("ukraine"))), value(variable(("allied",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("allied",constant("united_states"),constant("united_states"))), value(variable(("allied",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("china"),constant("china"))), value(variable(("appealed",constant("china"),constant("china"))), false)).
initialState(variable(("appealed",constant("china"),constant("iran"))), value(variable(("appealed",constant("china"),constant("iran"))), false)).
initialState(variable(("appealed",constant("china"),constant("israel"))), value(variable(("appealed",constant("china"),constant("israel"))), false)).
initialState(variable(("appealed",constant("china"),constant("russia"))), value(variable(("appealed",constant("china"),constant("russia"))), false)).
initialState(variable(("appealed",constant("china"),constant("ukraine"))), value(variable(("appealed",constant("china"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("china"),constant("united_states"))), value(variable(("appealed",constant("china"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("iran"),constant("china"))), value(variable(("appealed",constant("iran"),constant("china"))), false)).
initialState(variable(("appealed",constant("iran"),constant("iran"))), value(variable(("appealed",constant("iran"),constant("iran"))), false)).
initialState(variable(("appealed",constant("iran"),constant("israel"))), value(variable(("appealed",constant("iran"),constant("israel"))), false)).
initialState(variable(("appealed",constant("iran"),constant("russia"))), value(variable(("appealed",constant("iran"),constant("russia"))), false)).
initialState(variable(("appealed",constant("iran"),constant("ukraine"))), value(variable(("appealed",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("iran"),constant("united_states"))), value(variable(("appealed",constant("iran"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("israel"),constant("china"))), value(variable(("appealed",constant("israel"),constant("china"))), false)).
initialState(variable(("appealed",constant("israel"),constant("iran"))), value(variable(("appealed",constant("israel"),constant("iran"))), false)).
initialState(variable(("appealed",constant("israel"),constant("israel"))), value(variable(("appealed",constant("israel"),constant("israel"))), false)).
initialState(variable(("appealed",constant("israel"),constant("russia"))), value(variable(("appealed",constant("israel"),constant("russia"))), false)).
initialState(variable(("appealed",constant("israel"),constant("ukraine"))), value(variable(("appealed",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("israel"),constant("united_states"))), value(variable(("appealed",constant("israel"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("russia"),constant("china"))), value(variable(("appealed",constant("russia"),constant("china"))), false)).
initialState(variable(("appealed",constant("russia"),constant("iran"))), value(variable(("appealed",constant("russia"),constant("iran"))), false)).
initialState(variable(("appealed",constant("russia"),constant("israel"))), value(variable(("appealed",constant("russia"),constant("israel"))), false)).
initialState(variable(("appealed",constant("russia"),constant("russia"))), value(variable(("appealed",constant("russia"),constant("russia"))), false)).
initialState(variable(("appealed",constant("russia"),constant("ukraine"))), value(variable(("appealed",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("russia"),constant("united_states"))), value(variable(("appealed",constant("russia"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("china"))), value(variable(("appealed",constant("ukraine"),constant("china"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("iran"))), value(variable(("appealed",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("israel"))), value(variable(("appealed",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("russia"))), value(variable(("appealed",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("ukraine"))), value(variable(("appealed",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("ukraine"),constant("united_states"))), value(variable(("appealed",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("china"))), value(variable(("appealed",constant("united_states"),constant("china"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("iran"))), value(variable(("appealed",constant("united_states"),constant("iran"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("israel"))), value(variable(("appealed",constant("united_states"),constant("israel"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("russia"))), value(variable(("appealed",constant("united_states"),constant("russia"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("ukraine"))), value(variable(("appealed",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("appealed",constant("united_states"),constant("united_states"))), value(variable(("appealed",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("china"),constant("china"))), value(variable(("demanded",constant("china"),constant("china"))), false)).
initialState(variable(("demanded",constant("china"),constant("iran"))), value(variable(("demanded",constant("china"),constant("iran"))), false)).
initialState(variable(("demanded",constant("china"),constant("israel"))), value(variable(("demanded",constant("china"),constant("israel"))), false)).
initialState(variable(("demanded",constant("china"),constant("russia"))), value(variable(("demanded",constant("china"),constant("russia"))), false)).
initialState(variable(("demanded",constant("china"),constant("ukraine"))), value(variable(("demanded",constant("china"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("china"),constant("united_states"))), value(variable(("demanded",constant("china"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("iran"),constant("china"))), value(variable(("demanded",constant("iran"),constant("china"))), false)).
initialState(variable(("demanded",constant("iran"),constant("iran"))), value(variable(("demanded",constant("iran"),constant("iran"))), false)).
initialState(variable(("demanded",constant("iran"),constant("israel"))), value(variable(("demanded",constant("iran"),constant("israel"))), false)).
initialState(variable(("demanded",constant("iran"),constant("russia"))), value(variable(("demanded",constant("iran"),constant("russia"))), false)).
initialState(variable(("demanded",constant("iran"),constant("ukraine"))), value(variable(("demanded",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("iran"),constant("united_states"))), value(variable(("demanded",constant("iran"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("israel"),constant("china"))), value(variable(("demanded",constant("israel"),constant("china"))), false)).
initialState(variable(("demanded",constant("israel"),constant("iran"))), value(variable(("demanded",constant("israel"),constant("iran"))), false)).
initialState(variable(("demanded",constant("israel"),constant("israel"))), value(variable(("demanded",constant("israel"),constant("israel"))), false)).
initialState(variable(("demanded",constant("israel"),constant("russia"))), value(variable(("demanded",constant("israel"),constant("russia"))), false)).
initialState(variable(("demanded",constant("israel"),constant("ukraine"))), value(variable(("demanded",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("israel"),constant("united_states"))), value(variable(("demanded",constant("israel"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("russia"),constant("china"))), value(variable(("demanded",constant("russia"),constant("china"))), false)).
initialState(variable(("demanded",constant("russia"),constant("iran"))), value(variable(("demanded",constant("russia"),constant("iran"))), false)).
initialState(variable(("demanded",constant("russia"),constant("israel"))), value(variable(("demanded",constant("russia"),constant("israel"))), false)).
initialState(variable(("demanded",constant("russia"),constant("russia"))), value(variable(("demanded",constant("russia"),constant("russia"))), false)).
initialState(variable(("demanded",constant("russia"),constant("ukraine"))), value(variable(("demanded",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("russia"),constant("united_states"))), value(variable(("demanded",constant("russia"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("china"))), value(variable(("demanded",constant("ukraine"),constant("china"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("iran"))), value(variable(("demanded",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("israel"))), value(variable(("demanded",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("russia"))), value(variable(("demanded",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("ukraine"))), value(variable(("demanded",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("ukraine"),constant("united_states"))), value(variable(("demanded",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("china"))), value(variable(("demanded",constant("united_states"),constant("china"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("iran"))), value(variable(("demanded",constant("united_states"),constant("iran"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("israel"))), value(variable(("demanded",constant("united_states"),constant("israel"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("russia"))), value(variable(("demanded",constant("united_states"),constant("russia"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("ukraine"))), value(variable(("demanded",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("demanded",constant("united_states"),constant("united_states"))), value(variable(("demanded",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("china"),constant("china"))), value(variable(("dependent",constant("china"),constant("china"))), false)).
initialState(variable(("dependent",constant("china"),constant("iran"))), value(variable(("dependent",constant("china"),constant("iran"))), false)).
initialState(variable(("dependent",constant("china"),constant("israel"))), value(variable(("dependent",constant("china"),constant("israel"))), false)).
initialState(variable(("dependent",constant("china"),constant("russia"))), value(variable(("dependent",constant("china"),constant("russia"))), false)).
initialState(variable(("dependent",constant("china"),constant("ukraine"))), value(variable(("dependent",constant("china"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("china"),constant("united_states"))), value(variable(("dependent",constant("china"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("iran"),constant("china"))), value(variable(("dependent",constant("iran"),constant("china"))), false)).
initialState(variable(("dependent",constant("iran"),constant("iran"))), value(variable(("dependent",constant("iran"),constant("iran"))), false)).
initialState(variable(("dependent",constant("iran"),constant("israel"))), value(variable(("dependent",constant("iran"),constant("israel"))), false)).
initialState(variable(("dependent",constant("iran"),constant("russia"))), value(variable(("dependent",constant("iran"),constant("russia"))), false)).
initialState(variable(("dependent",constant("iran"),constant("ukraine"))), value(variable(("dependent",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("iran"),constant("united_states"))), value(variable(("dependent",constant("iran"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("israel"),constant("china"))), value(variable(("dependent",constant("israel"),constant("china"))), false)).
initialState(variable(("dependent",constant("israel"),constant("iran"))), value(variable(("dependent",constant("israel"),constant("iran"))), false)).
initialState(variable(("dependent",constant("israel"),constant("israel"))), value(variable(("dependent",constant("israel"),constant("israel"))), false)).
initialState(variable(("dependent",constant("israel"),constant("russia"))), value(variable(("dependent",constant("israel"),constant("russia"))), false)).
initialState(variable(("dependent",constant("israel"),constant("ukraine"))), value(variable(("dependent",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("israel"),constant("united_states"))), value(variable(("dependent",constant("israel"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("russia"),constant("china"))), value(variable(("dependent",constant("russia"),constant("china"))), true)).
initialState(variable(("dependent",constant("russia"),constant("iran"))), value(variable(("dependent",constant("russia"),constant("iran"))), false)).
initialState(variable(("dependent",constant("russia"),constant("israel"))), value(variable(("dependent",constant("russia"),constant("israel"))), false)).
initialState(variable(("dependent",constant("russia"),constant("russia"))), value(variable(("dependent",constant("russia"),constant("russia"))), false)).
initialState(variable(("dependent",constant("russia"),constant("ukraine"))), value(variable(("dependent",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("russia"),constant("united_states"))), value(variable(("dependent",constant("russia"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("china"))), value(variable(("dependent",constant("ukraine"),constant("china"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("iran"))), value(variable(("dependent",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("israel"))), value(variable(("dependent",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("russia"))), value(variable(("dependent",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("ukraine"))), value(variable(("dependent",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("ukraine"),constant("united_states"))), value(variable(("dependent",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("china"))), value(variable(("dependent",constant("united_states"),constant("china"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("iran"))), value(variable(("dependent",constant("united_states"),constant("iran"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("israel"))), value(variable(("dependent",constant("united_states"),constant("israel"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("russia"))), value(variable(("dependent",constant("united_states"),constant("russia"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("ukraine"))), value(variable(("dependent",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("dependent",constant("united_states"),constant("united_states"))), value(variable(("dependent",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("china"))), value(variable(("discontent",constant("china_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("iran"))), value(variable(("discontent",constant("china_pop"),constant("iran"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("israel"))), value(variable(("discontent",constant("china_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("russia"))), value(variable(("discontent",constant("china_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("ukraine"))), value(variable(("discontent",constant("china_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("china_pop"),constant("united_states"))), value(variable(("discontent",constant("china_pop"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("iran_pop"),constant("china"))), value(variable(("discontent",constant("iran_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("iran_pop"),constant("iran"))), value(variable(("discontent",constant("iran_pop"),constant("iran"))), true)).
initialState(variable(("discontent",constant("iran_pop"),constant("israel"))), value(variable(("discontent",constant("iran_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("iran_pop"),constant("russia"))), value(variable(("discontent",constant("iran_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("iran_pop"),constant("ukraine"))), value(variable(("discontent",constant("iran_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("iran_pop"),constant("united_states"))), value(variable(("discontent",constant("iran_pop"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("china"))), value(variable(("discontent",constant("israel_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("iran"))), value(variable(("discontent",constant("israel_pop"),constant("iran"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("israel"))), value(variable(("discontent",constant("israel_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("russia"))), value(variable(("discontent",constant("israel_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("ukraine"))), value(variable(("discontent",constant("israel_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("israel_pop"),constant("united_states"))), value(variable(("discontent",constant("israel_pop"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("china"))), value(variable(("discontent",constant("russia_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("iran"))), value(variable(("discontent",constant("russia_pop"),constant("iran"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("israel"))), value(variable(("discontent",constant("russia_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("russia"))), value(variable(("discontent",constant("russia_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("ukraine"))), value(variable(("discontent",constant("russia_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("russia_pop"),constant("united_states"))), value(variable(("discontent",constant("russia_pop"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("china"))), value(variable(("discontent",constant("ukraine_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("iran"))), value(variable(("discontent",constant("ukraine_pop"),constant("iran"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("israel"))), value(variable(("discontent",constant("ukraine_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("russia"))), value(variable(("discontent",constant("ukraine_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("ukraine"))), value(variable(("discontent",constant("ukraine_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("ukraine_pop"),constant("united_states"))), value(variable(("discontent",constant("ukraine_pop"),constant("united_states"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("china"))), value(variable(("discontent",constant("united_states_pop"),constant("china"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("iran"))), value(variable(("discontent",constant("united_states_pop"),constant("iran"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("israel"))), value(variable(("discontent",constant("united_states_pop"),constant("israel"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("russia"))), value(variable(("discontent",constant("united_states_pop"),constant("russia"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("ukraine"))), value(variable(("discontent",constant("united_states_pop"),constant("ukraine"))), false)).
initialState(variable(("discontent",constant("united_states_pop"),constant("united_states"))), value(variable(("discontent",constant("united_states_pop"),constant("united_states"))), false)).
initialState(variable(("economy",constant("china"))), value(variable(("economy",constant("china"))), 9)).
initialState(variable(("economy",constant("iran"))), value(variable(("economy",constant("iran"))), 4)).
initialState(variable(("economy",constant("israel"))), value(variable(("economy",constant("israel"))), 6)).
initialState(variable(("economy",constant("russia"))), value(variable(("economy",constant("russia"))), 7)).
initialState(variable(("economy",constant("ukraine"))), value(variable(("economy",constant("ukraine"))), 5)).
initialState(variable(("economy",constant("united_states"))), value(variable(("economy",constant("united_states"))), 10)).
initialState(variable(("fresh_alliance",constant("china"),constant("china"))), value(variable(("fresh_alliance",constant("china"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("china"),constant("iran"))), value(variable(("fresh_alliance",constant("china"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("china"),constant("israel"))), value(variable(("fresh_alliance",constant("china"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("china"),constant("russia"))), value(variable(("fresh_alliance",constant("china"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("china"),constant("ukraine"))), value(variable(("fresh_alliance",constant("china"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("china"),constant("united_states"))), value(variable(("fresh_alliance",constant("china"),constant("united_states"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("china"))), value(variable(("fresh_alliance",constant("iran"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("iran"))), value(variable(("fresh_alliance",constant("iran"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("israel"))), value(variable(("fresh_alliance",constant("iran"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("russia"))), value(variable(("fresh_alliance",constant("iran"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("ukraine"))), value(variable(("fresh_alliance",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("iran"),constant("united_states"))), value(variable(("fresh_alliance",constant("iran"),constant("united_states"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("china"))), value(variable(("fresh_alliance",constant("israel"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("iran"))), value(variable(("fresh_alliance",constant("israel"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("israel"))), value(variable(("fresh_alliance",constant("israel"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("russia"))), value(variable(("fresh_alliance",constant("israel"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("ukraine"))), value(variable(("fresh_alliance",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("israel"),constant("united_states"))), value(variable(("fresh_alliance",constant("israel"),constant("united_states"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("china"))), value(variable(("fresh_alliance",constant("russia"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("iran"))), value(variable(("fresh_alliance",constant("russia"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("israel"))), value(variable(("fresh_alliance",constant("russia"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("russia"))), value(variable(("fresh_alliance",constant("russia"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("ukraine"))), value(variable(("fresh_alliance",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("russia"),constant("united_states"))), value(variable(("fresh_alliance",constant("russia"),constant("united_states"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("china"))), value(variable(("fresh_alliance",constant("ukraine"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("iran"))), value(variable(("fresh_alliance",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("israel"))), value(variable(("fresh_alliance",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("russia"))), value(variable(("fresh_alliance",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("ukraine"))), value(variable(("fresh_alliance",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("ukraine"),constant("united_states"))), value(variable(("fresh_alliance",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("china"))), value(variable(("fresh_alliance",constant("united_states"),constant("china"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("iran"))), value(variable(("fresh_alliance",constant("united_states"),constant("iran"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("israel"))), value(variable(("fresh_alliance",constant("united_states"),constant("israel"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("russia"))), value(variable(("fresh_alliance",constant("united_states"),constant("russia"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("ukraine"))), value(variable(("fresh_alliance",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("fresh_alliance",constant("united_states"),constant("united_states"))), value(variable(("fresh_alliance",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("china"),constant("china"))), value(variable(("hostile",constant("china"),constant("china"))), false)).
initialState(variable(("hostile",constant("china"),constant("iran"))), value(variable(("hostile",constant("china"),constant("iran"))), false)).
initialState(variable(("hostile",constant("china"),constant("israel"))), value(variable(("hostile",constant("china"),constant("israel"))), true)).
initialState(variable(("hostile",constant("china"),constant("russia"))), value(variable(("hostile",constant("china"),constant("russia"))), false)).
initialState(variable(("hostile",constant("china"),constant("ukraine"))), value(variable(("hostile",constant("china"),constant("ukraine"))), false)).
initialState(variable(("hostile",constant("china"),constant("united_states"))), value(variable(("hostile",constant("china"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("iran"),constant("china"))), value(variable(("hostile",constant("iran"),constant("china"))), false)).
initialState(variable(("hostile",constant("iran"),constant("iran"))), value(variable(("hostile",constant("iran"),constant("iran"))), false)).
initialState(variable(("hostile",constant("iran"),constant("israel"))), value(variable(("hostile",constant("iran"),constant("israel"))), true)).
initialState(variable(("hostile",constant("iran"),constant("russia"))), value(variable(("hostile",constant("iran"),constant("russia"))), false)).
initialState(variable(("hostile",constant("iran"),constant("ukraine"))), value(variable(("hostile",constant("iran"),constant("ukraine"))), true)).
initialState(variable(("hostile",constant("iran"),constant("united_states"))), value(variable(("hostile",constant("iran"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("israel"),constant("china"))), value(variable(("hostile",constant("israel"),constant("china"))), true)).
initialState(variable(("hostile",constant("israel"),constant("iran"))), value(variable(("hostile",constant("israel"),constant("iran"))), true)).
initialState(variable(("hostile",constant("israel"),constant("israel"))), value(variable(("hostile",constant("israel"),constant("israel"))), false)).
initialState(variable(("hostile",constant("israel"),constant("russia"))), value(variable(("hostile",constant("israel"),constant("russia"))), false)).
initialState(variable(("hostile",constant("israel"),constant("ukraine"))), value(variable(("hostile",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("hostile",constant("israel"),constant("united_states"))), value(variable(("hostile",constant("israel"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("russia"),constant("china"))), value(variable(("hostile",constant("russia"),constant("china"))), false)).
initialState(variable(("hostile",constant("russia"),constant("iran"))), value(variable(("hostile",constant("russia"),constant("iran"))), false)).
initialState(variable(("hostile",constant("russia"),constant("israel"))), value(variable(("hostile",constant("russia"),constant("israel"))), false)).
initialState(variable(("hostile",constant("russia"),constant("russia"))), value(variable(("hostile",constant("russia"),constant("russia"))), false)).
initialState(variable(("hostile",constant("russia"),constant("ukraine"))), value(variable(("hostile",constant("russia"),constant("ukraine"))), true)).
initialState(variable(("hostile",constant("russia"),constant("united_states"))), value(variable(("hostile",constant("russia"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("ukraine"),constant("china"))), value(variable(("hostile",constant("ukraine"),constant("china"))), false)).
initialState(variable(("hostile",constant("ukraine"),constant("iran"))), value(variable(("hostile",constant("ukraine"),constant("iran"))), true)).
initialState(variable(("hostile",constant("ukraine"),constant("israel"))), value(variable(("hostile",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("hostile",constant("ukraine"),constant("russia"))), value(variable(("hostile",constant("ukraine"),constant("russia"))), true)).
initialState(variable(("hostile",constant("ukraine"),constant("ukraine"))), value(variable(("hostile",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("hostile",constant("ukraine"),constant("united_states"))), value(variable(("hostile",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("china"))), value(variable(("hostile",constant("united_states"),constant("china"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("iran"))), value(variable(("hostile",constant("united_states"),constant("iran"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("israel"))), value(variable(("hostile",constant("united_states"),constant("israel"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("russia"))), value(variable(("hostile",constant("united_states"),constant("russia"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("ukraine"))), value(variable(("hostile",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("hostile",constant("united_states"),constant("united_states"))), value(variable(("hostile",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("china"))), value(variable(("in_conflict",constant("china"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("iran"))), value(variable(("in_conflict",constant("china"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("israel"))), value(variable(("in_conflict",constant("china"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("russia"))), value(variable(("in_conflict",constant("china"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("ukraine"))), value(variable(("in_conflict",constant("china"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("china"),constant("united_states"))), value(variable(("in_conflict",constant("china"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("china"))), value(variable(("in_conflict",constant("iran"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("iran"))), value(variable(("in_conflict",constant("iran"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("israel"))), value(variable(("in_conflict",constant("iran"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("russia"))), value(variable(("in_conflict",constant("iran"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("ukraine"))), value(variable(("in_conflict",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("iran"),constant("united_states"))), value(variable(("in_conflict",constant("iran"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("china"))), value(variable(("in_conflict",constant("israel"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("iran"))), value(variable(("in_conflict",constant("israel"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("israel"))), value(variable(("in_conflict",constant("israel"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("russia"))), value(variable(("in_conflict",constant("israel"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("ukraine"))), value(variable(("in_conflict",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("israel"),constant("united_states"))), value(variable(("in_conflict",constant("israel"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("china"))), value(variable(("in_conflict",constant("russia"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("iran"))), value(variable(("in_conflict",constant("russia"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("israel"))), value(variable(("in_conflict",constant("russia"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("russia"))), value(variable(("in_conflict",constant("russia"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("ukraine"))), value(variable(("in_conflict",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("russia"),constant("united_states"))), value(variable(("in_conflict",constant("russia"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("china"))), value(variable(("in_conflict",constant("ukraine"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("iran"))), value(variable(("in_conflict",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("israel"))), value(variable(("in_conflict",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("russia"))), value(variable(("in_conflict",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("ukraine"))), value(variable(("in_conflict",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("ukraine"),constant("united_states"))), value(variable(("in_conflict",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("china"))), value(variable(("in_conflict",constant("united_states"),constant("china"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("iran"))), value(variable(("in_conflict",constant("united_states"),constant("iran"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("israel"))), value(variable(("in_conflict",constant("united_states"),constant("israel"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("russia"))), value(variable(("in_conflict",constant("united_states"),constant("russia"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("ukraine"))), value(variable(("in_conflict",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("in_conflict",constant("united_states"),constant("united_states"))), value(variable(("in_conflict",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("china"),constant("china"))), value(variable(("initiated",constant("china"),constant("china"))), false)).
initialState(variable(("initiated",constant("china"),constant("iran"))), value(variable(("initiated",constant("china"),constant("iran"))), false)).
initialState(variable(("initiated",constant("china"),constant("israel"))), value(variable(("initiated",constant("china"),constant("israel"))), false)).
initialState(variable(("initiated",constant("china"),constant("russia"))), value(variable(("initiated",constant("china"),constant("russia"))), false)).
initialState(variable(("initiated",constant("china"),constant("ukraine"))), value(variable(("initiated",constant("china"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("china"),constant("united_states"))), value(variable(("initiated",constant("china"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("iran"),constant("china"))), value(variable(("initiated",constant("iran"),constant("china"))), false)).
initialState(variable(("initiated",constant("iran"),constant("iran"))), value(variable(("initiated",constant("iran"),constant("iran"))), false)).
initialState(variable(("initiated",constant("iran"),constant("israel"))), value(variable(("initiated",constant("iran"),constant("israel"))), false)).
initialState(variable(("initiated",constant("iran"),constant("russia"))), value(variable(("initiated",constant("iran"),constant("russia"))), false)).
initialState(variable(("initiated",constant("iran"),constant("ukraine"))), value(variable(("initiated",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("iran"),constant("united_states"))), value(variable(("initiated",constant("iran"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("israel"),constant("china"))), value(variable(("initiated",constant("israel"),constant("china"))), false)).
initialState(variable(("initiated",constant("israel"),constant("iran"))), value(variable(("initiated",constant("israel"),constant("iran"))), false)).
initialState(variable(("initiated",constant("israel"),constant("israel"))), value(variable(("initiated",constant("israel"),constant("israel"))), false)).
initialState(variable(("initiated",constant("israel"),constant("russia"))), value(variable(("initiated",constant("israel"),constant("russia"))), false)).
initialState(variable(("initiated",constant("israel"),constant("ukraine"))), value(variable(("initiated",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("israel"),constant("united_states"))), value(variable(("initiated",constant("israel"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("russia"),constant("china"))), value(variable(("initiated",constant("russia"),constant("china"))), false)).
initialState(variable(("initiated",constant("russia"),constant("iran"))), value(variable(("initiated",constant("russia"),constant("iran"))), false)).
initialState(variable(("initiated",constant("russia"),constant("israel"))), value(variable(("initiated",constant("russia"),constant("israel"))), false)).
initialState(variable(("initiated",constant("russia"),constant("russia"))), value(variable(("initiated",constant("russia"),constant("russia"))), false)).
initialState(variable(("initiated",constant("russia"),constant("ukraine"))), value(variable(("initiated",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("russia"),constant("united_states"))), value(variable(("initiated",constant("russia"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("china"))), value(variable(("initiated",constant("ukraine"),constant("china"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("iran"))), value(variable(("initiated",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("israel"))), value(variable(("initiated",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("russia"))), value(variable(("initiated",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("ukraine"))), value(variable(("initiated",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("ukraine"),constant("united_states"))), value(variable(("initiated",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("china"))), value(variable(("initiated",constant("united_states"),constant("china"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("iran"))), value(variable(("initiated",constant("united_states"),constant("iran"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("israel"))), value(variable(("initiated",constant("united_states"),constant("israel"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("russia"))), value(variable(("initiated",constant("united_states"),constant("russia"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("ukraine"))), value(variable(("initiated",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("initiated",constant("united_states"),constant("united_states"))), value(variable(("initiated",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("major_power",constant("china"))), value(variable(("major_power",constant("china"))), true)).
initialState(variable(("major_power",constant("russia"))), value(variable(("major_power",constant("russia"))), true)).
initialState(variable(("major_power",constant("united_states"))), value(variable(("major_power",constant("united_states"))), true)).
initialState(variable(("mobilized",constant("china"),constant("china"))), value(variable(("mobilized",constant("china"),constant("china"))), false)).
initialState(variable(("mobilized",constant("china"),constant("iran"))), value(variable(("mobilized",constant("china"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("china"),constant("israel"))), value(variable(("mobilized",constant("china"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("china"),constant("russia"))), value(variable(("mobilized",constant("china"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("china"),constant("ukraine"))), value(variable(("mobilized",constant("china"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("china"),constant("united_states"))), value(variable(("mobilized",constant("china"),constant("united_states"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("china"))), value(variable(("mobilized",constant("iran"),constant("china"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("iran"))), value(variable(("mobilized",constant("iran"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("israel"))), value(variable(("mobilized",constant("iran"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("russia"))), value(variable(("mobilized",constant("iran"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("ukraine"))), value(variable(("mobilized",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("iran"),constant("united_states"))), value(variable(("mobilized",constant("iran"),constant("united_states"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("china"))), value(variable(("mobilized",constant("israel"),constant("china"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("iran"))), value(variable(("mobilized",constant("israel"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("israel"))), value(variable(("mobilized",constant("israel"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("russia"))), value(variable(("mobilized",constant("israel"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("ukraine"))), value(variable(("mobilized",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("israel"),constant("united_states"))), value(variable(("mobilized",constant("israel"),constant("united_states"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("china"))), value(variable(("mobilized",constant("russia"),constant("china"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("iran"))), value(variable(("mobilized",constant("russia"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("israel"))), value(variable(("mobilized",constant("russia"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("russia"))), value(variable(("mobilized",constant("russia"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("ukraine"))), value(variable(("mobilized",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("russia"),constant("united_states"))), value(variable(("mobilized",constant("russia"),constant("united_states"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("china"))), value(variable(("mobilized",constant("ukraine"),constant("china"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("iran"))), value(variable(("mobilized",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("israel"))), value(variable(("mobilized",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("russia"))), value(variable(("mobilized",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("ukraine"))), value(variable(("mobilized",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("ukraine"),constant("united_states"))), value(variable(("mobilized",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("china"))), value(variable(("mobilized",constant("united_states"),constant("china"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("iran"))), value(variable(("mobilized",constant("united_states"),constant("iran"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("israel"))), value(variable(("mobilized",constant("united_states"),constant("israel"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("russia"))), value(variable(("mobilized",constant("united_states"),constant("russia"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("ukraine"))), value(variable(("mobilized",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("mobilized",constant("united_states"),constant("united_states"))), value(variable(("mobilized",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("neutral",constant("china"),constant("iran"))), value(variable(("neutral",constant("china"),constant("iran"))), true)).
initialState(variable(("neutral",constant("china"),constant("russia"))), value(variable(("neutral",constant("china"),constant("russia"))), true)).
initialState(variable(("neutral",constant("china"),constant("ukraine"))), value(variable(("neutral",constant("china"),constant("ukraine"))), true)).
initialState(variable(("neutral",constant("china"),constant("united_states"))), value(variable(("neutral",constant("china"),constant("united_states"))), true)).
initialState(variable(("neutral",constant("iran"),constant("china"))), value(variable(("neutral",constant("iran"),constant("china"))), true)).
initialState(variable(("neutral",constant("iran"),constant("russia"))), value(variable(("neutral",constant("iran"),constant("russia"))), true)).
initialState(variable(("neutral",constant("israel"),constant("russia"))), value(variable(("neutral",constant("israel"),constant("russia"))), true)).
initialState(variable(("neutral",constant("israel"),constant("ukraine"))), value(variable(("neutral",constant("israel"),constant("ukraine"))), true)).
initialState(variable(("neutral",constant("israel"),constant("united_states"))), value(variable(("neutral",constant("israel"),constant("united_states"))), true)).
initialState(variable(("neutral",constant("russia"),constant("china"))), value(variable(("neutral",constant("russia"),constant("china"))), true)).
initialState(variable(("neutral",constant("russia"),constant("iran"))), value(variable(("neutral",constant("russia"),constant("iran"))), true)).
initialState(variable(("neutral",constant("russia"),constant("israel"))), value(variable(("neutral",constant("russia"),constant("israel"))), true)).
initialState(variable(("neutral",constant("russia"),constant("united_states"))), value(variable(("neutral",constant("russia"),constant("united_states"))), true)).
initialState(variable(("neutral",constant("ukraine"),constant("china"))), value(variable(("neutral",constant("ukraine"),constant("china"))), true)).
initialState(variable(("neutral",constant("ukraine"),constant("israel"))), value(variable(("neutral",constant("ukraine"),constant("israel"))), true)).
initialState(variable(("neutral",constant("ukraine"),constant("united_states"))), value(variable(("neutral",constant("ukraine"),constant("united_states"))), true)).
initialState(variable(("neutral",constant("united_states"),constant("china"))), value(variable(("neutral",constant("united_states"),constant("china"))), true)).
initialState(variable(("neutral",constant("united_states"),constant("israel"))), value(variable(("neutral",constant("united_states"),constant("israel"))), true)).
initialState(variable(("neutral",constant("united_states"),constant("russia"))), value(variable(("neutral",constant("united_states"),constant("russia"))), true)).
initialState(variable(("neutral",constant("united_states"),constant("ukraine"))), value(variable(("neutral",constant("united_states"),constant("ukraine"))), true)).
initialState(variable(("occupies",constant("china"),constant("china"))), value(variable(("occupies",constant("china"),constant("china"))), false)).
initialState(variable(("occupies",constant("china"),constant("iran"))), value(variable(("occupies",constant("china"),constant("iran"))), false)).
initialState(variable(("occupies",constant("china"),constant("israel"))), value(variable(("occupies",constant("china"),constant("israel"))), false)).
initialState(variable(("occupies",constant("china"),constant("russia"))), value(variable(("occupies",constant("china"),constant("russia"))), false)).
initialState(variable(("occupies",constant("china"),constant("ukraine"))), value(variable(("occupies",constant("china"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("china"),constant("united_states"))), value(variable(("occupies",constant("china"),constant("united_states"))), false)).
initialState(variable(("occupies",constant("iran"),constant("china"))), value(variable(("occupies",constant("iran"),constant("china"))), false)).
initialState(variable(("occupies",constant("iran"),constant("iran"))), value(variable(("occupies",constant("iran"),constant("iran"))), false)).
initialState(variable(("occupies",constant("iran"),constant("israel"))), value(variable(("occupies",constant("iran"),constant("israel"))), false)).
initialState(variable(("occupies",constant("iran"),constant("russia"))), value(variable(("occupies",constant("iran"),constant("russia"))), false)).
initialState(variable(("occupies",constant("iran"),constant("ukraine"))), value(variable(("occupies",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("iran"),constant("united_states"))), value(variable(("occupies",constant("iran"),constant("united_states"))), false)).
initialState(variable(("occupies",constant("israel"),constant("china"))), value(variable(("occupies",constant("israel"),constant("china"))), false)).
initialState(variable(("occupies",constant("israel"),constant("iran"))), value(variable(("occupies",constant("israel"),constant("iran"))), false)).
initialState(variable(("occupies",constant("israel"),constant("israel"))), value(variable(("occupies",constant("israel"),constant("israel"))), false)).
initialState(variable(("occupies",constant("israel"),constant("russia"))), value(variable(("occupies",constant("israel"),constant("russia"))), false)).
initialState(variable(("occupies",constant("israel"),constant("ukraine"))), value(variable(("occupies",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("israel"),constant("united_states"))), value(variable(("occupies",constant("israel"),constant("united_states"))), false)).
initialState(variable(("occupies",constant("russia"),constant("china"))), value(variable(("occupies",constant("russia"),constant("china"))), false)).
initialState(variable(("occupies",constant("russia"),constant("iran"))), value(variable(("occupies",constant("russia"),constant("iran"))), false)).
initialState(variable(("occupies",constant("russia"),constant("israel"))), value(variable(("occupies",constant("russia"),constant("israel"))), false)).
initialState(variable(("occupies",constant("russia"),constant("russia"))), value(variable(("occupies",constant("russia"),constant("russia"))), false)).
initialState(variable(("occupies",constant("russia"),constant("ukraine"))), value(variable(("occupies",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("russia"),constant("united_states"))), value(variable(("occupies",constant("russia"),constant("united_states"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("china"))), value(variable(("occupies",constant("ukraine"),constant("china"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("iran"))), value(variable(("occupies",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("israel"))), value(variable(("occupies",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("russia"))), value(variable(("occupies",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("ukraine"))), value(variable(("occupies",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("ukraine"),constant("united_states"))), value(variable(("occupies",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("china"))), value(variable(("occupies",constant("united_states"),constant("china"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("iran"))), value(variable(("occupies",constant("united_states"),constant("iran"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("israel"))), value(variable(("occupies",constant("united_states"),constant("israel"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("russia"))), value(variable(("occupies",constant("united_states"),constant("russia"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("ukraine"))), value(variable(("occupies",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("occupies",constant("united_states"),constant("united_states"))), value(variable(("occupies",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("partners",constant("china"),constant("china"))), value(variable(("partners",constant("china"),constant("china"))), false)).
initialState(variable(("partners",constant("china"),constant("iran"))), value(variable(("partners",constant("china"),constant("iran"))), true)).
initialState(variable(("partners",constant("china"),constant("israel"))), value(variable(("partners",constant("china"),constant("israel"))), false)).
initialState(variable(("partners",constant("china"),constant("russia"))), value(variable(("partners",constant("china"),constant("russia"))), true)).
initialState(variable(("partners",constant("china"),constant("ukraine"))), value(variable(("partners",constant("china"),constant("ukraine"))), false)).
initialState(variable(("partners",constant("china"),constant("united_states"))), value(variable(("partners",constant("china"),constant("united_states"))), true)).
initialState(variable(("partners",constant("iran"),constant("china"))), value(variable(("partners",constant("iran"),constant("china"))), true)).
initialState(variable(("partners",constant("iran"),constant("iran"))), value(variable(("partners",constant("iran"),constant("iran"))), false)).
initialState(variable(("partners",constant("iran"),constant("israel"))), value(variable(("partners",constant("iran"),constant("israel"))), false)).
initialState(variable(("partners",constant("iran"),constant("russia"))), value(variable(("partners",constant("iran"),constant("russia"))), false)).
initialState(variable(("partners",constant("iran"),constant("ukraine"))), value(variable(("partners",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("partners",constant("iran"),constant("united_states"))), value(variable(("partners",constant("iran"),constant("united_states"))), false)).
initialState(variable(("partners",constant("israel"),constant("china"))), value(variable(("partners",constant("israel"),constant("china"))), false)).
initialState(variable(("partners",constant("israel"),constant("iran"))), value(variable(("partners",constant("israel"),constant("iran"))), false)).
initialState(variable(("partners",constant("israel"),constant("israel"))), value(variable(("partners",constant("israel"),constant("israel"))), false)).
initialState(variable(("partners",constant("israel"),constant("russia"))), value(variable(("partners",constant("israel"),constant("russia"))), false)).
initialState(variable(("partners",constant("israel"),constant("ukraine"))), value(variable(("partners",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("partners",constant("israel"),constant("united_states"))), value(variable(("partners",constant("israel"),constant("united_states"))), true)).
initialState(variable(("partners",constant("russia"),constant("china"))), value(variable(("partners",constant("russia"),constant("china"))), true)).
initialState(variable(("partners",constant("russia"),constant("iran"))), value(variable(("partners",constant("russia"),constant("iran"))), false)).
initialState(variable(("partners",constant("russia"),constant("israel"))), value(variable(("partners",constant("russia"),constant("israel"))), false)).
initialState(variable(("partners",constant("russia"),constant("russia"))), value(variable(("partners",constant("russia"),constant("russia"))), false)).
initialState(variable(("partners",constant("russia"),constant("ukraine"))), value(variable(("partners",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("partners",constant("russia"),constant("united_states"))), value(variable(("partners",constant("russia"),constant("united_states"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("china"))), value(variable(("partners",constant("ukraine"),constant("china"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("iran"))), value(variable(("partners",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("israel"))), value(variable(("partners",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("russia"))), value(variable(("partners",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("ukraine"))), value(variable(("partners",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("partners",constant("ukraine"),constant("united_states"))), value(variable(("partners",constant("ukraine"),constant("united_states"))), true)).
initialState(variable(("partners",constant("united_states"),constant("china"))), value(variable(("partners",constant("united_states"),constant("china"))), true)).
initialState(variable(("partners",constant("united_states"),constant("iran"))), value(variable(("partners",constant("united_states"),constant("iran"))), false)).
initialState(variable(("partners",constant("united_states"),constant("israel"))), value(variable(("partners",constant("united_states"),constant("israel"))), true)).
initialState(variable(("partners",constant("united_states"),constant("russia"))), value(variable(("partners",constant("united_states"),constant("russia"))), false)).
initialState(variable(("partners",constant("united_states"),constant("ukraine"))), value(variable(("partners",constant("united_states"),constant("ukraine"))), true)).
initialState(variable(("partners",constant("united_states"),constant("united_states"))), value(variable(("partners",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("population_of",constant("china_pop"),constant("china"))), value(variable(("population_of",constant("china_pop"),constant("china"))), true)).
initialState(variable(("population_of",constant("iran_pop"),constant("iran"))), value(variable(("population_of",constant("iran_pop"),constant("iran"))), true)).
initialState(variable(("population_of",constant("israel_pop"),constant("israel"))), value(variable(("population_of",constant("israel_pop"),constant("israel"))), true)).
initialState(variable(("population_of",constant("russia_pop"),constant("russia"))), value(variable(("population_of",constant("russia_pop"),constant("russia"))), true)).
initialState(variable(("population_of",constant("ukraine_pop"),constant("ukraine"))), value(variable(("population_of",constant("ukraine_pop"),constant("ukraine"))), true)).
initialState(variable(("population_of",constant("united_states_pop"),constant("united_states"))), value(variable(("population_of",constant("united_states_pop"),constant("united_states"))), true)).
initialState(variable(("protesting",constant("china_pop"),constant("china"))), value(variable(("protesting",constant("china_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("china_pop"),constant("iran"))), value(variable(("protesting",constant("china_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("china_pop"),constant("israel"))), value(variable(("protesting",constant("china_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("china_pop"),constant("russia"))), value(variable(("protesting",constant("china_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("china_pop"),constant("ukraine"))), value(variable(("protesting",constant("china_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("china_pop"),constant("united_states"))), value(variable(("protesting",constant("china_pop"),constant("united_states"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("china"))), value(variable(("protesting",constant("iran_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("iran"))), value(variable(("protesting",constant("iran_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("israel"))), value(variable(("protesting",constant("iran_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("russia"))), value(variable(("protesting",constant("iran_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("ukraine"))), value(variable(("protesting",constant("iran_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("iran_pop"),constant("united_states"))), value(variable(("protesting",constant("iran_pop"),constant("united_states"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("china"))), value(variable(("protesting",constant("israel_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("iran"))), value(variable(("protesting",constant("israel_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("israel"))), value(variable(("protesting",constant("israel_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("russia"))), value(variable(("protesting",constant("israel_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("ukraine"))), value(variable(("protesting",constant("israel_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("israel_pop"),constant("united_states"))), value(variable(("protesting",constant("israel_pop"),constant("united_states"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("china"))), value(variable(("protesting",constant("russia_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("iran"))), value(variable(("protesting",constant("russia_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("israel"))), value(variable(("protesting",constant("russia_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("russia"))), value(variable(("protesting",constant("russia_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("ukraine"))), value(variable(("protesting",constant("russia_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("russia_pop"),constant("united_states"))), value(variable(("protesting",constant("russia_pop"),constant("united_states"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("china"))), value(variable(("protesting",constant("ukraine_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("iran"))), value(variable(("protesting",constant("ukraine_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("israel"))), value(variable(("protesting",constant("ukraine_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("russia"))), value(variable(("protesting",constant("ukraine_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("ukraine"))), value(variable(("protesting",constant("ukraine_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("ukraine_pop"),constant("united_states"))), value(variable(("protesting",constant("ukraine_pop"),constant("united_states"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("china"))), value(variable(("protesting",constant("united_states_pop"),constant("china"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("iran"))), value(variable(("protesting",constant("united_states_pop"),constant("iran"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("israel"))), value(variable(("protesting",constant("united_states_pop"),constant("israel"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("russia"))), value(variable(("protesting",constant("united_states_pop"),constant("russia"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("ukraine"))), value(variable(("protesting",constant("united_states_pop"),constant("ukraine"))), false)).
initialState(variable(("protesting",constant("united_states_pop"),constant("united_states"))), value(variable(("protesting",constant("united_states_pop"),constant("united_states"))), false)).
initialState(variable(("revisionist",constant("iran"))), value(variable(("revisionist",constant("iran"))), true)).
initialState(variable(("revisionist",constant("russia"))), value(variable(("revisionist",constant("russia"))), true)).
initialState(variable(("sanctions",constant("china"),constant("china"))), value(variable(("sanctions",constant("china"),constant("china"))), false)).
initialState(variable(("sanctions",constant("china"),constant("iran"))), value(variable(("sanctions",constant("china"),constant("iran"))), false)).
initialState(variable(("sanctions",constant("china"),constant("israel"))), value(variable(("sanctions",constant("china"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("china"),constant("russia"))), value(variable(("sanctions",constant("china"),constant("russia"))), false)).
initialState(variable(("sanctions",constant("china"),constant("ukraine"))), value(variable(("sanctions",constant("china"),constant("ukraine"))), false)).
initialState(variable(("sanctions",constant("china"),constant("united_states"))), value(variable(("sanctions",constant("china"),constant("united_states"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("china"))), value(variable(("sanctions",constant("iran"),constant("china"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("iran"))), value(variable(("sanctions",constant("iran"),constant("iran"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("israel"))), value(variable(("sanctions",constant("iran"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("russia"))), value(variable(("sanctions",constant("iran"),constant("russia"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("ukraine"))), value(variable(("sanctions",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("sanctions",constant("iran"),constant("united_states"))), value(variable(("sanctions",constant("iran"),constant("united_states"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("china"))), value(variable(("sanctions",constant("israel"),constant("china"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("iran"))), value(variable(("sanctions",constant("israel"),constant("iran"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("israel"))), value(variable(("sanctions",constant("israel"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("russia"))), value(variable(("sanctions",constant("israel"),constant("russia"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("ukraine"))), value(variable(("sanctions",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("sanctions",constant("israel"),constant("united_states"))), value(variable(("sanctions",constant("israel"),constant("united_states"))), false)).
initialState(variable(("sanctions",constant("russia"),constant("china"))), value(variable(("sanctions",constant("russia"),constant("china"))), false)).
initialState(variable(("sanctions",constant("russia"),constant("iran"))), value(variable(("sanctions",constant("russia"),constant("iran"))), false)).
initialState(variable(("sanctions",constant("russia"),constant("israel"))), value(variable(("sanctions",constant("russia"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("russia"),constant("russia"))), value(variable(("sanctions",constant("russia"),constant("russia"))), false)).
initialState(variable(("sanctions",constant("russia"),constant("ukraine"))), value(variable(("sanctions",constant("russia"),constant("ukraine"))), true)).
initialState(variable(("sanctions",constant("russia"),constant("united_states"))), value(variable(("sanctions",constant("russia"),constant("united_states"))), false)).
initialState(variable(("sanctions",constant("ukraine"),constant("china"))), value(variable(("sanctions",constant("ukraine"),constant("china"))), false)).
initialState(variable(("sanctions",constant("ukraine"),constant("iran"))), value(variable(("sanctions",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("sanctions",constant("ukraine"),constant("israel"))), value(variable(("sanctions",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("ukraine"),constant("russia"))), value(variable(("sanctions",constant("ukraine"),constant("russia"))), true)).
initialState(variable(("sanctions",constant("ukraine"),constant("ukraine"))), value(variable(("sanctions",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("sanctions",constant("ukraine"),constant("united_states"))), value(variable(("sanctions",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("sanctions",constant("united_states"),constant("china"))), value(variable(("sanctions",constant("united_states"),constant("china"))), false)).
initialState(variable(("sanctions",constant("united_states"),constant("iran"))), value(variable(("sanctions",constant("united_states"),constant("iran"))), true)).
initialState(variable(("sanctions",constant("united_states"),constant("israel"))), value(variable(("sanctions",constant("united_states"),constant("israel"))), false)).
initialState(variable(("sanctions",constant("united_states"),constant("russia"))), value(variable(("sanctions",constant("united_states"),constant("russia"))), true)).
initialState(variable(("sanctions",constant("united_states"),constant("ukraine"))), value(variable(("sanctions",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("sanctions",constant("united_states"),constant("united_states"))), value(variable(("sanctions",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("strike_reach",constant("china"))), value(variable(("strike_reach",constant("china"))), true)).
initialState(variable(("strike_reach",constant("iran"))), value(variable(("strike_reach",constant("iran"))), true)).
initialState(variable(("strike_reach",constant("israel"))), value(variable(("strike_reach",constant("israel"))), true)).
initialState(variable(("strike_reach",constant("russia"))), value(variable(("strike_reach",constant("russia"))), true)).
initialState(variable(("strike_reach",constant("united_states"))), value(variable(("strike_reach",constant("united_states"))), true)).
initialState(variable(("talks",constant("china"),constant("china"))), value(variable(("talks",constant("china"),constant("china"))), false)).
initialState(variable(("talks",constant("china"),constant("iran"))), value(variable(("talks",constant("china"),constant("iran"))), false)).
initialState(variable(("talks",constant("china"),constant("israel"))), value(variable(("talks",constant("china"),constant("israel"))), false)).
initialState(variable(("talks",constant("china"),constant("russia"))), value(variable(("talks",constant("china"),constant("russia"))), false)).
initialState(variable(("talks",constant("china"),constant("ukraine"))), value(variable(("talks",constant("china"),constant("ukraine"))), false)).
initialState(variable(("talks",constant("china"),constant("united_states"))), value(variable(("talks",constant("china"),constant("united_states"))), false)).
initialState(variable(("talks",constant("iran"),constant("china"))), value(variable(("talks",constant("iran"),constant("china"))), false)).
initialState(variable(("talks",constant("iran"),constant("iran"))), value(variable(("talks",constant("iran"),constant("iran"))), false)).
initialState(variable(("talks",constant("iran"),constant("israel"))), value(variable(("talks",constant("iran"),constant("israel"))), false)).
initialState(variable(("talks",constant("iran"),constant("russia"))), value(variable(("talks",constant("iran"),constant("russia"))), false)).
initialState(variable(("talks",constant("iran"),constant("ukraine"))), value(variable(("talks",constant("iran"),constant("ukraine"))), true)).
initialState(variable(("talks",constant("iran"),constant("united_states"))), value(variable(("talks",constant("iran"),constant("united_states"))), true)).
initialState(variable(("talks",constant("israel"),constant("china"))), value(variable(("talks",constant("israel"),constant("china"))), false)).
initialState(variable(("talks",constant("israel"),constant("iran"))), value(variable(("talks",constant("israel"),constant("iran"))), false)).
initialState(variable(("talks",constant("israel"),constant("israel"))), value(variable(("talks",constant("israel"),constant("israel"))), false)).
initialState(variable(("talks",constant("israel"),constant("russia"))), value(variable(("talks",constant("israel"),constant("russia"))), false)).
initialState(variable(("talks",constant("israel"),constant("ukraine"))), value(variable(("talks",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("talks",constant("israel"),constant("united_states"))), value(variable(("talks",constant("israel"),constant("united_states"))), false)).
initialState(variable(("talks",constant("russia"),constant("china"))), value(variable(("talks",constant("russia"),constant("china"))), false)).
initialState(variable(("talks",constant("russia"),constant("iran"))), value(variable(("talks",constant("russia"),constant("iran"))), false)).
initialState(variable(("talks",constant("russia"),constant("israel"))), value(variable(("talks",constant("russia"),constant("israel"))), false)).
initialState(variable(("talks",constant("russia"),constant("russia"))), value(variable(("talks",constant("russia"),constant("russia"))), false)).
initialState(variable(("talks",constant("russia"),constant("ukraine"))), value(variable(("talks",constant("russia"),constant("ukraine"))), true)).
initialState(variable(("talks",constant("russia"),constant("united_states"))), value(variable(("talks",constant("russia"),constant("united_states"))), false)).
initialState(variable(("talks",constant("ukraine"),constant("china"))), value(variable(("talks",constant("ukraine"),constant("china"))), false)).
initialState(variable(("talks",constant("ukraine"),constant("iran"))), value(variable(("talks",constant("ukraine"),constant("iran"))), true)).
initialState(variable(("talks",constant("ukraine"),constant("israel"))), value(variable(("talks",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("talks",constant("ukraine"),constant("russia"))), value(variable(("talks",constant("ukraine"),constant("russia"))), true)).
initialState(variable(("talks",constant("ukraine"),constant("ukraine"))), value(variable(("talks",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("talks",constant("ukraine"),constant("united_states"))), value(variable(("talks",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("talks",constant("united_states"),constant("china"))), value(variable(("talks",constant("united_states"),constant("china"))), false)).
initialState(variable(("talks",constant("united_states"),constant("iran"))), value(variable(("talks",constant("united_states"),constant("iran"))), true)).
initialState(variable(("talks",constant("united_states"),constant("israel"))), value(variable(("talks",constant("united_states"),constant("israel"))), false)).
initialState(variable(("talks",constant("united_states"),constant("russia"))), value(variable(("talks",constant("united_states"),constant("russia"))), false)).
initialState(variable(("talks",constant("united_states"),constant("ukraine"))), value(variable(("talks",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("talks",constant("united_states"),constant("united_states"))), value(variable(("talks",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("tense",constant("china"),constant("china"))), value(variable(("tense",constant("china"),constant("china"))), false)).
initialState(variable(("tense",constant("china"),constant("iran"))), value(variable(("tense",constant("china"),constant("iran"))), false)).
initialState(variable(("tense",constant("china"),constant("israel"))), value(variable(("tense",constant("china"),constant("israel"))), false)).
initialState(variable(("tense",constant("china"),constant("russia"))), value(variable(("tense",constant("china"),constant("russia"))), false)).
initialState(variable(("tense",constant("china"),constant("ukraine"))), value(variable(("tense",constant("china"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("china"),constant("united_states"))), value(variable(("tense",constant("china"),constant("united_states"))), false)).
initialState(variable(("tense",constant("iran"),constant("china"))), value(variable(("tense",constant("iran"),constant("china"))), false)).
initialState(variable(("tense",constant("iran"),constant("iran"))), value(variable(("tense",constant("iran"),constant("iran"))), false)).
initialState(variable(("tense",constant("iran"),constant("israel"))), value(variable(("tense",constant("iran"),constant("israel"))), false)).
initialState(variable(("tense",constant("iran"),constant("russia"))), value(variable(("tense",constant("iran"),constant("russia"))), false)).
initialState(variable(("tense",constant("iran"),constant("ukraine"))), value(variable(("tense",constant("iran"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("iran"),constant("united_states"))), value(variable(("tense",constant("iran"),constant("united_states"))), true)).
initialState(variable(("tense",constant("israel"),constant("china"))), value(variable(("tense",constant("israel"),constant("china"))), false)).
initialState(variable(("tense",constant("israel"),constant("iran"))), value(variable(("tense",constant("israel"),constant("iran"))), false)).
initialState(variable(("tense",constant("israel"),constant("israel"))), value(variable(("tense",constant("israel"),constant("israel"))), false)).
initialState(variable(("tense",constant("israel"),constant("russia"))), value(variable(("tense",constant("israel"),constant("russia"))), false)).
initialState(variable(("tense",constant("israel"),constant("ukraine"))), value(variable(("tense",constant("israel"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("israel"),constant("united_states"))), value(variable(("tense",constant("israel"),constant("united_states"))), false)).
initialState(variable(("tense",constant("russia"),constant("china"))), value(variable(("tense",constant("russia"),constant("china"))), false)).
initialState(variable(("tense",constant("russia"),constant("iran"))), value(variable(("tense",constant("russia"),constant("iran"))), false)).
initialState(variable(("tense",constant("russia"),constant("israel"))), value(variable(("tense",constant("russia"),constant("israel"))), false)).
initialState(variable(("tense",constant("russia"),constant("russia"))), value(variable(("tense",constant("russia"),constant("russia"))), false)).
initialState(variable(("tense",constant("russia"),constant("ukraine"))), value(variable(("tense",constant("russia"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("russia"),constant("united_states"))), value(variable(("tense",constant("russia"),constant("united_states"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("china"))), value(variable(("tense",constant("ukraine"),constant("china"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("iran"))), value(variable(("tense",constant("ukraine"),constant("iran"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("israel"))), value(variable(("tense",constant("ukraine"),constant("israel"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("russia"))), value(variable(("tense",constant("ukraine"),constant("russia"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("ukraine"))), value(variable(("tense",constant("ukraine"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("ukraine"),constant("united_states"))), value(variable(("tense",constant("ukraine"),constant("united_states"))), false)).
initialState(variable(("tense",constant("united_states"),constant("china"))), value(variable(("tense",constant("united_states"),constant("china"))), false)).
initialState(variable(("tense",constant("united_states"),constant("iran"))), value(variable(("tense",constant("united_states"),constant("iran"))), true)).
initialState(variable(("tense",constant("united_states"),constant("israel"))), value(variable(("tense",constant("united_states"),constant("israel"))), false)).
initialState(variable(("tense",constant("united_states"),constant("russia"))), value(variable(("tense",constant("united_states"),constant("russia"))), false)).
initialState(variable(("tense",constant("united_states"),constant("ukraine"))), value(variable(("tense",constant("united_states"),constant("ukraine"))), false)).
initialState(variable(("tense",constant("united_states"),constant("united_states"))), value(variable(("tense",constant("united_states"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("china"))), value(variable(("uprising",constant("china_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("iran"))), value(variable(("uprising",constant("china_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("israel"))), value(variable(("uprising",constant("china_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("russia"))), value(variable(("uprising",constant("china_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("ukraine"))), value(variable(("uprising",constant("china_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("china_pop"),constant("united_states"))), value(variable(("uprising",constant("china_pop"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("china"))), value(variable(("uprising",constant("iran_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("iran"))), value(variable(("uprising",constant("iran_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("israel"))), value(variable(("uprising",constant("iran_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("russia"))), value(variable(("uprising",constant("iran_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("ukraine"))), value(variable(("uprising",constant("iran_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("iran_pop"),constant("united_states"))), value(variable(("uprising",constant("iran_pop"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("china"))), value(variable(("uprising",constant("israel_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("iran"))), value(variable(("uprising",constant("israel_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("israel"))), value(variable(("uprising",constant("israel_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("russia"))), value(variable(("uprising",constant("israel_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("ukraine"))), value(variable(("uprising",constant("israel_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("israel_pop"),constant("united_states"))), value(variable(("uprising",constant("israel_pop"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("china"))), value(variable(("uprising",constant("russia_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("iran"))), value(variable(("uprising",constant("russia_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("israel"))), value(variable(("uprising",constant("russia_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("russia"))), value(variable(("uprising",constant("russia_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("ukraine"))), value(variable(("uprising",constant("russia_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("russia_pop"),constant("united_states"))), value(variable(("uprising",constant("russia_pop"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("china"))), value(variable(("uprising",constant("ukraine_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("iran"))), value(variable(("uprising",constant("ukraine_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("israel"))), value(variable(("uprising",constant("ukraine_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("russia"))), value(variable(("uprising",constant("ukraine_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("ukraine"))), value(variable(("uprising",constant("ukraine_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("ukraine_pop"),constant("united_states"))), value(variable(("uprising",constant("ukraine_pop"),constant("united_states"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("china"))), value(variable(("uprising",constant("united_states_pop"),constant("china"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("iran"))), value(variable(("uprising",constant("united_states_pop"),constant("iran"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("israel"))), value(variable(("uprising",constant("united_states_pop"),constant("israel"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("russia"))), value(variable(("uprising",constant("united_states_pop"),constant("russia"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("ukraine"))), value(variable(("uprising",constant("united_states_pop"),constant("ukraine"))), false)).
initialState(variable(("uprising",constant("united_states_pop"),constant("united_states"))), value(variable(("uprising",constant("united_states_pop"),constant("united_states"))), false)).
numConst(expr(none, 0), 0) :- action(action(("liberate",S,T))).
numConst(expr(none, 0), 0) :- action(action(("occupy",S,T,P))).
numConst(expr(none, 0), 0) :- action(action(("surrender",S,T))).
numConst(expr(none, 1), 1) :- action(action(("answer_appeal",S,T))).
numConst(expr(none, 1), 1) :- action(action(("arm_ally",S,T,ADV))).
numConst(expr(none, 1), 1) :- action(action(("arm_partner",S,T,ADV))).
numConst(expr(none, 1), 1) :- action(action(("concede_demand",S,T))).
numConst(expr(none, 1), 1) :- action(action(("concede_under_duress",S,T))).
numConst(expr(none, 1), 1) :- action(action(("provide_aid",S,T))).
numConst(expr(none, 1), 1) :- action(action(("sustain_ally",S,T,ADV))).
numConst(expr(none, 2), 2) :- action(action(("mobilize",A,T))).
numConst(expr(none, 2), 2) :- action(action(("offensive",S,T,P))).
numConst(expr(none, 3), 3) :- action(action(("attack",S,T,P))).
numConst(expr(none, 3), 3) :- action(action(("join_war",X,S,T,P))).
numConst(expr(none, 4), 4) :- action(action(("strike",S,T,P))).
numConst(expr(none, 9), 9) :- action(action(("recover",C))).
numConst(expr(variable(("economy",A)), 0), 0) :- action(action(("mobilize",A,T))).
numConst(expr(variable(("economy",B)), 0), 0) :- action(action(("defect_to",A,B,C))).
numConst(expr(variable(("economy",C)), 0), 0) :- action(action(("defect_to",A,B,C))).
numConst(expr(variable(("economy",C)), 0), 0) :- action(action(("recover",C))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("answer_appeal",S,T))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("arm_ally",S,T,ADV))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("arm_partner",S,T,ADV))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("attack",S,T,P))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("concede_demand",S,T))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("concede_under_duress",S,T))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("offensive",S,T,P))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("provide_aid",S,T))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("strike",S,T,P))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("surrender",S,T))).
numConst(expr(variable(("economy",S)), 0), 0) :- action(action(("sustain_ally",S,T,ADV))).
numConst(expr(variable(("economy",S)), 1), 1) :- action(action(("join_war",X,S,T,P))).
numConst(expr(variable(("economy",S)), 2), 2) :- action(action(("impose_sanctions",S,T,P))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("arm_ally",S,T,ADV))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("arm_partner",S,T,ADV))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("impose_sanctions",S,T,P))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("liberate",S,T))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("occupy",S,T,P))).
numConst(expr(variable(("economy",T)), 0), 0) :- action(action(("sustain_ally",S,T,ADV))).
numConst(expr(variable(("economy",T)), 1), 1) :- action(action(("attack",S,T,P))).
numConst(expr(variable(("economy",T)), 1), 1) :- action(action(("strike",S,T,P))).
numConst(expr(variable(("economy",X)), 0), 0) :- action(action(("join_war",X,S,T,P))).
numEffect(action(("answer_appeal",S,T)), variable(("economy",S)), -1) :- action(action(("answer_appeal",S,T))).
numEffect(action(("answer_appeal",S,T)), variable(("economy",T)), 1) :- action(action(("answer_appeal",S,T))).
numEffect(action(("arm_ally",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("arm_ally",S,T,ADV))).
numEffect(action(("arm_partner",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("arm_partner",S,T,ADV))).
numEffect(action(("atrocity",S,T,P)), variable(("economy",T)), -2) :- action(action(("atrocity",S,T,P))).
numEffect(action(("attack",S,T,P)), variable(("economy",S)), -2) :- action(action(("attack",S,T,P))).
numEffect(action(("attack",S,T,P)), variable(("economy",T)), -2) :- action(action(("attack",S,T,P))).
numEffect(action(("concede_demand",S,T)), variable(("economy",S)), -1) :- action(action(("concede_demand",S,T))).
numEffect(action(("concede_demand",S,T)), variable(("economy",T)), 1) :- action(action(("concede_demand",S,T))).
numEffect(action(("concede_under_duress",S,T)), variable(("economy",S)), -1) :- action(action(("concede_under_duress",S,T))).
numEffect(action(("concede_under_duress",S,T)), variable(("economy",T)), 1) :- action(action(("concede_under_duress",S,T))).
numEffect(action(("covert_op",S,T,P)), variable(("economy",T)), -1) :- action(action(("covert_op",S,T,P))).
numEffect(action(("crush_uprising",G,P)), variable(("economy",G)), -1) :- action(action(("crush_uprising",G,P))).
numEffect(action(("exploit_occupation",S,T,P)), variable(("economy",S)), 1) :- action(action(("exploit_occupation",S,T,P))).
numEffect(action(("exploit_occupation",S,T,P)), variable(("economy",T)), -1) :- action(action(("exploit_occupation",S,T,P))).
numEffect(action(("government_falls",G,P)), variable(("economy",G)), -1) :- action(action(("government_falls",G,P))).
numEffect(action(("impose_sanctions",S,T,P)), variable(("economy",S)), -1) :- action(action(("impose_sanctions",S,T,P))).
numEffect(action(("impose_sanctions",S,T,P)), variable(("economy",T)), -1) :- action(action(("impose_sanctions",S,T,P))).
numEffect(action(("join_war",X,S,T,P)), variable(("economy",S)), -2) :- action(action(("join_war",X,S,T,P))).
numEffect(action(("join_war",X,S,T,P)), variable(("economy",X)), -2) :- action(action(("join_war",X,S,T,P))).
numEffect(action(("mobilize",A,T)), variable(("economy",A)), -1) :- action(action(("mobilize",A,T))).
numEffect(action(("offensive",S,T,P)), variable(("economy",S)), -1) :- action(action(("offensive",S,T,P))).
numEffect(action(("offensive",S,T,P)), variable(("economy",T)), -2) :- action(action(("offensive",S,T,P))).
numEffect(action(("provide_aid",S,T)), variable(("economy",S)), -1) :- action(action(("provide_aid",S,T))).
numEffect(action(("provide_aid",S,T)), variable(("economy",T)), 1) :- action(action(("provide_aid",S,T))).
numEffect(action(("recover",C)), variable(("economy",C)), 1) :- action(action(("recover",C))).
numEffect(action(("sanction_dependent",S,T,P)), variable(("economy",S)), -1) :- action(action(("sanction_dependent",S,T,P))).
numEffect(action(("sanction_dependent",S,T,P)), variable(("economy",T)), -2) :- action(action(("sanction_dependent",S,T,P))).
numEffect(action(("sanction_supplier",S,T,P)), variable(("economy",S)), -2) :- action(action(("sanction_supplier",S,T,P))).
numEffect(action(("sanction_supplier",S,T,P)), variable(("economy",T)), -1) :- action(action(("sanction_supplier",S,T,P))).
numEffect(action(("skirmish",S,T,P)), variable(("economy",T)), -1) :- action(action(("skirmish",S,T,P))).
numEffect(action(("strike",S,T,P)), variable(("economy",S)), -2) :- action(action(("strike",S,T,P))).
numEffect(action(("strike",S,T,P)), variable(("economy",T)), -2) :- action(action(("strike",S,T,P))).
numEffect(action(("sustain_ally",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("sustain_ally",S,T,ADV))).
numEffect(action(("sustain_ally",S,T,ADV)), variable(("economy",T)), 1) :- action(action(("sustain_ally",S,T,ADV))).
numPrecondition(action(("answer_appeal",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("answer_appeal",S,T))).
numPrecondition(action(("arm_ally",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally",S,T,ADV))).
numPrecondition(action(("arm_ally",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally",S,T,ADV))).
numPrecondition(action(("arm_partner",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("arm_partner",S,T,ADV))).
numPrecondition(action(("arm_partner",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("arm_partner",S,T,ADV))).
numPrecondition(action(("attack",S,T,P)), le, expr(none, 3), expr(variable(("economy",S)), 0)) :- action(action(("attack",S,T,P))).
numPrecondition(action(("concede_demand",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("concede_demand",S,T))).
numPrecondition(action(("concede_under_duress",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("concede_under_duress",S,T))).
numPrecondition(action(("defect_to",A,B,C)), lt, expr(variable(("economy",B)), 0), expr(variable(("economy",C)), 0)) :- action(action(("defect_to",A,B,C))).
numPrecondition(action(("impose_sanctions",S,T,P)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 2)) :- action(action(("impose_sanctions",S,T,P))).
numPrecondition(action(("join_war",X,S,T,P)), le, expr(none, 3), expr(variable(("economy",X)), 0)) :- action(action(("join_war",X,S,T,P))).
numPrecondition(action(("liberate",S,T)), le, expr(variable(("economy",T)), 0), expr(none, 0)) :- action(action(("liberate",S,T))).
numPrecondition(action(("mobilize",A,T)), le, expr(none, 2), expr(variable(("economy",A)), 0)) :- action(action(("mobilize",A,T))).
numPrecondition(action(("occupy",S,T,P)), le, expr(variable(("economy",T)), 0), expr(none, 0)) :- action(action(("occupy",S,T,P))).
numPrecondition(action(("offensive",S,T,P)), le, expr(none, 2), expr(variable(("economy",S)), 0)) :- action(action(("offensive",S,T,P))).
numPrecondition(action(("provide_aid",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("provide_aid",S,T))).
numPrecondition(action(("recover",C)), le, expr(variable(("economy",C)), 0), expr(none, 9)) :- action(action(("recover",C))).
numPrecondition(action(("strike",S,T,P)), le, expr(none, 4), expr(variable(("economy",S)), 0)) :- action(action(("strike",S,T,P))).
numPrecondition(action(("surrender",S,T)), le, expr(variable(("economy",S)), 0), expr(none, 0)) :- action(action(("surrender",S,T))).
numPrecondition(action(("sustain_ally",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("sustain_ally",S,T,ADV))).
numPrecondition(action(("sustain_ally",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("sustain_ally",S,T,ADV))).
numTerm(expr(variable(("economy",A)), 0), 1, variable(("economy",A))) :- action(action(("mobilize",A,T))).
numTerm(expr(variable(("economy",B)), 0), 1, variable(("economy",B))) :- action(action(("defect_to",A,B,C))).
numTerm(expr(variable(("economy",C)), 0), 1, variable(("economy",C))) :- action(action(("defect_to",A,B,C))).
numTerm(expr(variable(("economy",C)), 0), 1, variable(("economy",C))) :- action(action(("recover",C))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("answer_appeal",S,T))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("arm_ally",S,T,ADV))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("arm_partner",S,T,ADV))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("attack",S,T,P))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("concede_demand",S,T))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("concede_under_duress",S,T))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("offensive",S,T,P))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("provide_aid",S,T))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("strike",S,T,P))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("surrender",S,T))).
numTerm(expr(variable(("economy",S)), 0), 1, variable(("economy",S))) :- action(action(("sustain_ally",S,T,ADV))).
numTerm(expr(variable(("economy",S)), 1), 1, variable(("economy",S))) :- action(action(("join_war",X,S,T,P))).
numTerm(expr(variable(("economy",S)), 2), 1, variable(("economy",S))) :- action(action(("impose_sanctions",S,T,P))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("arm_ally",S,T,ADV))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("arm_partner",S,T,ADV))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("impose_sanctions",S,T,P))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("liberate",S,T))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("occupy",S,T,P))).
numTerm(expr(variable(("economy",T)), 0), 1, variable(("economy",T))) :- action(action(("sustain_ally",S,T,ADV))).
numTerm(expr(variable(("economy",T)), 1), 1, variable(("economy",T))) :- action(action(("attack",S,T,P))).
numTerm(expr(variable(("economy",T)), 1), 1, variable(("economy",T))) :- action(action(("strike",S,T,P))).
numTerm(expr(variable(("economy",X)), 0), 1, variable(("economy",X))) :- action(action(("join_war",X,S,T,P))).
numVariable(variable(("economy",C))) :- has(C, type("country")).
orDisjunct(action(("appeal_for_support",S,T,ADV)), or(0), 0, variable(("hostile",S,ADV)), value(variable(("hostile",S,ADV)), true)) :- action(action(("appeal_for_support",S,T,ADV))).
orDisjunct(action(("appeal_for_support",S,T,ADV)), or(0), 1, variable(("in_conflict",S,ADV)), value(variable(("in_conflict",S,ADV)), true)) :- action(action(("appeal_for_support",S,T,ADV))).
orDisjunct(action(("arm_ally",S,T,ADV)), or(0), 0, variable(("hostile",T,ADV)), value(variable(("hostile",T,ADV)), true)) :- action(action(("arm_ally",S,T,ADV))).
orDisjunct(action(("arm_ally",S,T,ADV)), or(0), 1, variable(("in_conflict",T,ADV)), value(variable(("in_conflict",T,ADV)), true)) :- action(action(("arm_ally",S,T,ADV))).
orDisjunct(action(("arm_partner",S,T,ADV)), or(0), 0, variable(("hostile",T,ADV)), value(variable(("hostile",T,ADV)), true)) :- action(action(("arm_partner",S,T,ADV))).
orDisjunct(action(("arm_partner",S,T,ADV)), or(0), 1, variable(("in_conflict",T,ADV)), value(variable(("in_conflict",T,ADV)), true)) :- action(action(("arm_partner",S,T,ADV))).
orDisjunct(action(("atrocity",S,T,P)), or(0), 0, variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("atrocity",S,T,P))).
orDisjunct(action(("atrocity",S,T,P)), or(0), 1, variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("atrocity",S,T,P))).
orDisjunct(action(("attack",S,T,P)), or(0), 0, variable(("mobilized",T,S)), value(variable(("mobilized",T,S)), false)) :- action(action(("attack",S,T,P))).
orDisjunct(action(("back_ally",X,S,T)), or(0), 0, variable(("neutral",X,S)), value(variable(("neutral",X,S)), true)) :- action(action(("back_ally",X,S,T))).
orDisjunct(action(("back_ally",X,S,T)), or(0), 1, variable(("tense",X,S)), value(variable(("tense",X,S)), true)) :- action(action(("back_ally",X,S,T))).
orDisjunct(action(("cut_aid",S,T)), or(0), 0, variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("cut_aid",S,T))).
orDisjunct(action(("cut_aid",S,T)), or(0), 1, variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("cut_aid",S,T))).
orDisjunct(action(("cut_aid",S,T)), or(0), 2, variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("cut_aid",S,T))).
orDisjunct(action(("cut_ties",S,T)), or(0), 0, variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("cut_ties",S,T))).
orDisjunct(action(("cut_ties",S,T)), or(0), 1, variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("cut_ties",S,T))).
orDisjunct(action(("cut_ties",S,T)), or(0), 2, variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("cut_ties",S,T))).
orDisjunct(action(("expel_diplomats",S,T)), or(0), 0, variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("expel_diplomats",S,T))).
orDisjunct(action(("expel_diplomats",S,T)), or(0), 1, variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("expel_diplomats",S,T))).
orDisjunct(action(("form_alliance",A,B,C)), or(0), 0, variable(("neutral",A,B)), value(variable(("neutral",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("form_alliance",A,B,C)), or(0), 1, variable(("partners",A,B)), value(variable(("partners",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("form_alliance",A,B,C)), or(1), 0, variable(("hostile",A,C)), value(variable(("hostile",A,C)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("form_alliance",A,B,C)), or(1), 1, variable(("in_conflict",A,C)), value(variable(("in_conflict",A,C)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("form_alliance",A,B,C)), or(2), 0, variable(("hostile",B,C)), value(variable(("hostile",B,C)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("form_alliance",A,B,C)), or(2), 1, variable(("in_conflict",B,C)), value(variable(("in_conflict",B,C)), true)) :- action(action(("form_alliance",A,B,C))).
orDisjunct(action(("impose_sanctions",S,T,P)), or(0), 0, variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
orDisjunct(action(("impose_sanctions",S,T,P)), or(0), 1, variable(("dependent",S,T)), value(variable(("dependent",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
orDisjunct(action(("impose_sanctions",S,T,P)), or(0), 1, variable(("dependent",T,S)), value(variable(("dependent",T,S)), false)) :- action(action(("impose_sanctions",S,T,P))).
orDisjunct(action(("join_war",X,S,T,P)), or(0), 0, variable(("mobilized",S,X)), value(variable(("mobilized",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
orDisjunct(action(("mediate",M,S,T)), or(0), 0, variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate",M,S,T)), or(0), 1, variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate",M,S,T)), or(1), 0, variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate",M,S,T)), or(1), 1, variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate",M,S,T)), or(2), 0, variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate",M,S,T)), or(2), 1, variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(0), 0, variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(0), 1, variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(1), 0, variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(1), 1, variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(2), 0, variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("mediate_conflict",M,S,T)), or(2), 1, variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
orDisjunct(action(("press_demands",S,T)), or(0), 0, variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("press_demands",S,T))).
orDisjunct(action(("press_demands",S,T)), or(0), 1, variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("press_demands",S,T))).
orDisjunct(action(("renounce_alliance",A,B)), or(0), 0, variable(("tense",A,B)), value(variable(("tense",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
orDisjunct(action(("renounce_alliance",A,B)), or(0), 1, variable(("hostile",A,B)), value(variable(("hostile",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
orDisjunct(action(("renounce_alliance",A,B)), or(0), 2, variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
orDisjunct(action(("reward_reform",S,T,P)), or(0), 0, variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("reward_reform",S,T,P))).
orDisjunct(action(("reward_reform",S,T,P)), or(0), 1, variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("reward_reform",S,T,P))).
orDisjunct(action(("strike",S,T,P)), or(0), 0, variable(("mobilized",T,S)), value(variable(("mobilized",T,S)), false)) :- action(action(("strike",S,T,P))).
orDisjunctId(action(("appeal_for_support",S,T,ADV)), or(0), 0) :- action(action(("appeal_for_support",S,T,ADV))).
orDisjunctId(action(("appeal_for_support",S,T,ADV)), or(0), 1) :- action(action(("appeal_for_support",S,T,ADV))).
orDisjunctId(action(("arm_ally",S,T,ADV)), or(0), 0) :- action(action(("arm_ally",S,T,ADV))).
orDisjunctId(action(("arm_ally",S,T,ADV)), or(0), 1) :- action(action(("arm_ally",S,T,ADV))).
orDisjunctId(action(("arm_partner",S,T,ADV)), or(0), 0) :- action(action(("arm_partner",S,T,ADV))).
orDisjunctId(action(("arm_partner",S,T,ADV)), or(0), 1) :- action(action(("arm_partner",S,T,ADV))).
orDisjunctId(action(("atrocity",S,T,P)), or(0), 0) :- action(action(("atrocity",S,T,P))).
orDisjunctId(action(("atrocity",S,T,P)), or(0), 1) :- action(action(("atrocity",S,T,P))).
orDisjunctId(action(("attack",S,T,P)), or(0), 0) :- action(action(("attack",S,T,P))).
orDisjunctId(action(("attack",S,T,P)), or(0), 1) :- action(action(("attack",S,T,P))).
orDisjunctId(action(("back_ally",X,S,T)), or(0), 0) :- action(action(("back_ally",X,S,T))).
orDisjunctId(action(("back_ally",X,S,T)), or(0), 1) :- action(action(("back_ally",X,S,T))).
orDisjunctId(action(("cut_aid",S,T)), or(0), 0) :- action(action(("cut_aid",S,T))).
orDisjunctId(action(("cut_aid",S,T)), or(0), 1) :- action(action(("cut_aid",S,T))).
orDisjunctId(action(("cut_aid",S,T)), or(0), 2) :- action(action(("cut_aid",S,T))).
orDisjunctId(action(("cut_ties",S,T)), or(0), 0) :- action(action(("cut_ties",S,T))).
orDisjunctId(action(("cut_ties",S,T)), or(0), 1) :- action(action(("cut_ties",S,T))).
orDisjunctId(action(("cut_ties",S,T)), or(0), 2) :- action(action(("cut_ties",S,T))).
orDisjunctId(action(("expel_diplomats",S,T)), or(0), 0) :- action(action(("expel_diplomats",S,T))).
orDisjunctId(action(("expel_diplomats",S,T)), or(0), 1) :- action(action(("expel_diplomats",S,T))).
orDisjunctId(action(("form_alliance",A,B,C)), or(0), 0) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("form_alliance",A,B,C)), or(0), 1) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("form_alliance",A,B,C)), or(1), 0) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("form_alliance",A,B,C)), or(1), 1) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("form_alliance",A,B,C)), or(2), 0) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("form_alliance",A,B,C)), or(2), 1) :- action(action(("form_alliance",A,B,C))).
orDisjunctId(action(("impose_sanctions",S,T,P)), or(0), 0) :- action(action(("impose_sanctions",S,T,P))).
orDisjunctId(action(("impose_sanctions",S,T,P)), or(0), 1) :- action(action(("impose_sanctions",S,T,P))).
orDisjunctId(action(("join_war",X,S,T,P)), or(0), 0) :- action(action(("join_war",X,S,T,P))).
orDisjunctId(action(("join_war",X,S,T,P)), or(0), 1) :- action(action(("join_war",X,S,T,P))).
orDisjunctId(action(("mediate",M,S,T)), or(0), 0) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate",M,S,T)), or(0), 1) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate",M,S,T)), or(1), 0) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate",M,S,T)), or(1), 1) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate",M,S,T)), or(2), 0) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate",M,S,T)), or(2), 1) :- action(action(("mediate",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(0), 0) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(0), 1) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(1), 0) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(1), 1) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(2), 0) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("mediate_conflict",M,S,T)), or(2), 1) :- action(action(("mediate_conflict",M,S,T))).
orDisjunctId(action(("press_demands",S,T)), or(0), 0) :- action(action(("press_demands",S,T))).
orDisjunctId(action(("press_demands",S,T)), or(0), 1) :- action(action(("press_demands",S,T))).
orDisjunctId(action(("renounce_alliance",A,B)), or(0), 0) :- action(action(("renounce_alliance",A,B))).
orDisjunctId(action(("renounce_alliance",A,B)), or(0), 1) :- action(action(("renounce_alliance",A,B))).
orDisjunctId(action(("renounce_alliance",A,B)), or(0), 2) :- action(action(("renounce_alliance",A,B))).
orDisjunctId(action(("reward_reform",S,T,P)), or(0), 0) :- action(action(("reward_reform",S,T,P))).
orDisjunctId(action(("reward_reform",S,T,P)), or(0), 1) :- action(action(("reward_reform",S,T,P))).
orDisjunctId(action(("strike",S,T,P)), or(0), 0) :- action(action(("strike",S,T,P))).
orDisjunctId(action(("strike",S,T,P)), or(0), 1) :- action(action(("strike",S,T,P))).
orDisjunctNum(action(("attack",S,T,P)), or(0), 1, lt, expr(variable(("economy",T)), 1), expr(variable(("economy",S)), 0)) :- action(action(("attack",S,T,P))).
orDisjunctNum(action(("join_war",X,S,T,P)), or(0), 1, lt, expr(variable(("economy",S)), 1), expr(variable(("economy",X)), 0)) :- action(action(("join_war",X,S,T,P))).
orDisjunctNum(action(("strike",S,T,P)), or(0), 1, lt, expr(variable(("economy",T)), 1), expr(variable(("economy",S)), 0)) :- action(action(("strike",S,T,P))).
orGroup(action(("appeal_for_support",S,T,ADV)), or(0)) :- action(action(("appeal_for_support",S,T,ADV))).
orGroup(action(("arm_ally",S,T,ADV)), or(0)) :- action(action(("arm_ally",S,T,ADV))).
orGroup(action(("arm_partner",S,T,ADV)), or(0)) :- action(action(("arm_partner",S,T,ADV))).
orGroup(action(("atrocity",S,T,P)), or(0)) :- action(action(("atrocity",S,T,P))).
orGroup(action(("attack",S,T,P)), or(0)) :- action(action(("attack",S,T,P))).
orGroup(action(("back_ally",X,S,T)), or(0)) :- action(action(("back_ally",X,S,T))).
orGroup(action(("cut_aid",S,T)), or(0)) :- action(action(("cut_aid",S,T))).
orGroup(action(("cut_ties",S,T)), or(0)) :- action(action(("cut_ties",S,T))).
orGroup(action(("expel_diplomats",S,T)), or(0)) :- action(action(("expel_diplomats",S,T))).
orGroup(action(("form_alliance",A,B,C)), or(0)) :- action(action(("form_alliance",A,B,C))).
orGroup(action(("form_alliance",A,B,C)), or(1)) :- action(action(("form_alliance",A,B,C))).
orGroup(action(("form_alliance",A,B,C)), or(2)) :- action(action(("form_alliance",A,B,C))).
orGroup(action(("impose_sanctions",S,T,P)), or(0)) :- action(action(("impose_sanctions",S,T,P))).
orGroup(action(("join_war",X,S,T,P)), or(0)) :- action(action(("join_war",X,S,T,P))).
orGroup(action(("mediate",M,S,T)), or(0)) :- action(action(("mediate",M,S,T))).
orGroup(action(("mediate",M,S,T)), or(1)) :- action(action(("mediate",M,S,T))).
orGroup(action(("mediate",M,S,T)), or(2)) :- action(action(("mediate",M,S,T))).
orGroup(action(("mediate_conflict",M,S,T)), or(0)) :- action(action(("mediate_conflict",M,S,T))).
orGroup(action(("mediate_conflict",M,S,T)), or(1)) :- action(action(("mediate_conflict",M,S,T))).
orGroup(action(("mediate_conflict",M,S,T)), or(2)) :- action(action(("mediate_conflict",M,S,T))).
orGroup(action(("press_demands",S,T)), or(0)) :- action(action(("press_demands",S,T))).
orGroup(action(("renounce_alliance",A,B)), or(0)) :- action(action(("renounce_alliance",A,B))).
orGroup(action(("reward_reform",S,T,P)), or(0)) :- action(action(("reward_reform",S,T,P))).
orGroup(action(("strike",S,T,P)), or(0)) :- action(action(("strike",S,T,P))).
postcondition(action(("answer_appeal",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("answer_appeal",S,T))).
postcondition(action(("answer_appeal",S,T)), effect(unconditional), variable(("appealed",T,S)), value(variable(("appealed",T,S)), false)) :- action(action(("answer_appeal",S,T))).
postcondition(action(("answer_appeal",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("answer_appeal",S,T))).
postcondition(action(("answer_appeal",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), true)) :- action(action(("answer_appeal",S,T))).
postcondition(action(("appeal_for_support",S,T,ADV)), effect(unconditional), variable(("appealed",S,T)), value(variable(("appealed",S,T)), true)) :- action(action(("appeal_for_support",S,T,ADV))).
postcondition(action(("arm_ally",S,T,ADV)), effect(unconditional), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("arm_ally",S,T,ADV))).
postcondition(action(("arm_partner",S,T,ADV)), effect(unconditional), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("arm_partner",S,T,ADV))).
postcondition(action(("atrocity",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("atrocity",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("allied",T,S)), value(variable(("allied",T,S)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), true)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), true)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("attack",S,T,P)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("attack",S,T,P))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("hostile",S,X)), value(variable(("hostile",S,X)), true)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("neutral",S,X)), value(variable(("neutral",S,X)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("neutral",X,S)), value(variable(("neutral",X,S)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("tense",S,X)), value(variable(("tense",S,X)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("tense",X,S)), value(variable(("tense",X,S)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("backslide",G,P)), effect(unconditional), variable(("discontent",P,G)), value(variable(("discontent",P,G)), true)) :- action(action(("backslide",G,P))).
postcondition(action(("backslide",G,P)), effect(unconditional), variable(("reformed",G)), value(variable(("reformed",G)), false)) :- action(action(("backslide",G,P))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("ceasefire",S,T))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), true)) :- action(action(("ceasefire",S,T))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("ceasefire",S,T))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), false)) :- action(action(("ceasefire",S,T))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), false)) :- action(action(("ceasefire",S,T))).
postcondition(action(("ceasefire",S,T)), effect(unconditional), variable(("initiated",T,S)), value(variable(("initiated",T,S)), false)) :- action(action(("ceasefire",S,T))).
postcondition(action(("concede",G,P)), effect(unconditional), variable(("discontent",P,G)), value(variable(("discontent",P,G)), false)) :- action(action(("concede",G,P))).
postcondition(action(("concede",G,P)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("concede",G,P))).
postcondition(action(("concede",G,P)), effect(unconditional), variable(("reformed",G)), value(variable(("reformed",G)), true)) :- action(action(("concede",G,P))).
postcondition(action(("concede_demand",S,T)), effect(unconditional), variable(("demanded",T,S)), value(variable(("demanded",T,S)), false)) :- action(action(("concede_demand",S,T))).
postcondition(action(("concede_demand",S,T)), effect(unconditional), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("concede_demand",S,T))).
postcondition(action(("concede_demand",S,T)), effect(unconditional), variable(("neutral",T,S)), value(variable(("neutral",T,S)), true)) :- action(action(("concede_demand",S,T))).
postcondition(action(("concede_demand",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), false)) :- action(action(("concede_demand",S,T))).
postcondition(action(("concede_demand",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), false)) :- action(action(("concede_demand",S,T))).
postcondition(action(("concede_under_duress",S,T)), effect(unconditional), variable(("demanded",T,S)), value(variable(("demanded",T,S)), false)) :- action(action(("concede_under_duress",S,T))).
postcondition(action(("concede_under_duress",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("concede_under_duress",S,T))).
postcondition(action(("concede_under_duress",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("concede_under_duress",S,T))).
postcondition(action(("concede_under_duress",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("concede_under_duress",S,T))).
postcondition(action(("concede_under_duress",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), true)) :- action(action(("concede_under_duress",S,T))).
postcondition(action(("condemn",S,G,P)), effect(unconditional), variable(("neutral",G,S)), value(variable(("neutral",G,S)), false)) :- action(action(("condemn",S,G,P))).
postcondition(action(("condemn",S,G,P)), effect(unconditional), variable(("neutral",S,G)), value(variable(("neutral",S,G)), false)) :- action(action(("condemn",S,G,P))).
postcondition(action(("condemn",S,G,P)), effect(unconditional), variable(("tense",G,S)), value(variable(("tense",G,S)), true)) :- action(action(("condemn",S,G,P))).
postcondition(action(("condemn",S,G,P)), effect(unconditional), variable(("tense",S,G)), value(variable(("tense",S,G)), true)) :- action(action(("condemn",S,G,P))).
postcondition(action(("condemn_aggression",X,S,T)), effect(unconditional), variable(("neutral",S,X)), value(variable(("neutral",S,X)), false)) :- action(action(("condemn_aggression",X,S,T))).
postcondition(action(("condemn_aggression",X,S,T)), effect(unconditional), variable(("neutral",X,S)), value(variable(("neutral",X,S)), false)) :- action(action(("condemn_aggression",X,S,T))).
postcondition(action(("condemn_aggression",X,S,T)), effect(unconditional), variable(("tense",S,X)), value(variable(("tense",S,X)), true)) :- action(action(("condemn_aggression",X,S,T))).
postcondition(action(("condemn_aggression",X,S,T)), effect(unconditional), variable(("tense",X,S)), value(variable(("tense",X,S)), true)) :- action(action(("condemn_aggression",X,S,T))).
postcondition(action(("consult",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("consult",S,T))).
postcondition(action(("consult",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("consult",S,T))).
postcondition(action(("counter_sanctions",S,T)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("counter_sanctions",S,T))).
postcondition(action(("covert_op",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("covert_op",S,T,P))).
postcondition(action(("crackdown",G,P)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("crackdown",G,P))).
postcondition(action(("crackdown",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("crackdown",G,P))).
postcondition(action(("crush_uprising",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("crush_uprising",G,P))).
postcondition(action(("crush_uprising",G,P)), effect(unconditional), variable(("uprising",P,G)), value(variable(("uprising",P,G)), false)) :- action(action(("crush_uprising",G,P))).
postcondition(action(("cut_aid",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), false)) :- action(action(("cut_aid",S,T))).
postcondition(action(("cut_ties",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("cut_ties",S,T))).
postcondition(action(("cut_ties",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("cut_ties",S,T))).
postcondition(action(("deescalate",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("deescalate",S,T))).
postcondition(action(("deescalate",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("deescalate",S,T))).
postcondition(action(("deescalate",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("deescalate",S,T))).
postcondition(action(("deescalate",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), true)) :- action(action(("deescalate",S,T))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("deescalate_relief",S,T,P)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), true)) :- action(action(("deescalate_relief",S,T,P))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("allied",A,C)), value(variable(("allied",A,C)), true)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), false)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("allied",C,A)), value(variable(("allied",C,A)), true)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,C)), value(variable(("fresh_alliance",A,C)), true)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("defect_to",A,B,C)), effect(unconditional), variable(("fresh_alliance",C,A)), value(variable(("fresh_alliance",C,A)), true)) :- action(action(("defect_to",A,B,C))).
postcondition(action(("demand",S,T)), effect(unconditional), variable(("demanded",S,T)), value(variable(("demanded",S,T)), true)) :- action(action(("demand",S,T))).
postcondition(action(("demand",S,T)), effect(unconditional), variable(("neutral",S,T)), value(variable(("neutral",S,T)), false)) :- action(action(("demand",S,T))).
postcondition(action(("demand",S,T)), effect(unconditional), variable(("neutral",T,S)), value(variable(("neutral",T,S)), false)) :- action(action(("demand",S,T))).
postcondition(action(("demand",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("demand",S,T))).
postcondition(action(("demand",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), true)) :- action(action(("demand",S,T))).
postcondition(action(("demobilize",A,T)), effect(unconditional), variable(("mobilized",A,T)), value(variable(("mobilized",A,T)), false)) :- action(action(("demobilize",A,T))).
postcondition(action(("divert",G,T,P)), effect(unconditional), variable(("neutral",G,T)), value(variable(("neutral",G,T)), false)) :- action(action(("divert",G,T,P))).
postcondition(action(("divert",G,T,P)), effect(unconditional), variable(("neutral",T,G)), value(variable(("neutral",T,G)), false)) :- action(action(("divert",G,T,P))).
postcondition(action(("divert",G,T,P)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("divert",G,T,P))).
postcondition(action(("divert",G,T,P)), effect(unconditional), variable(("tense",G,T)), value(variable(("tense",G,T)), true)) :- action(action(("divert",G,T,P))).
postcondition(action(("divert",G,T,P)), effect(unconditional), variable(("tense",T,G)), value(variable(("tense",T,G)), true)) :- action(action(("divert",G,T,P))).
postcondition(action(("ease_repression",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), false)) :- action(action(("ease_repression",G,P))).
postcondition(action(("expel_diplomats",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("expel_diplomats",S,T))).
postcondition(action(("expel_diplomats",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("expel_diplomats",S,T))).
postcondition(action(("exploit_occupation",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("exploit_occupation",S,T,P))).
postcondition(action(("forge_ties",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("forge_ties",S,T))).
postcondition(action(("forge_ties",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), true)) :- action(action(("forge_ties",S,T))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("discontent",P,G)), value(variable(("discontent",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("reformed",G)), value(variable(("reformed",G)), true)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("uprising",P,G)), value(variable(("uprising",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("allied",S,X)), value(variable(("allied",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("discontent",P,S)), value(variable(("discontent",P,S)), true)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("hostile",S,X)), value(variable(("hostile",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("hostile",X,S)), value(variable(("hostile",X,S)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("in_conflict",S,X)), value(variable(("in_conflict",S,X)), true)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("in_conflict",X,S)), value(variable(("in_conflict",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("initiated",X,S)), value(variable(("initiated",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("partners",S,X)), value(variable(("partners",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("partners",X,S)), value(variable(("partners",X,S)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("talks",S,X)), value(variable(("talks",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("join_war",X,S,T,P)), effect(unconditional), variable(("talks",X,S)), value(variable(("talks",X,S)), false)) :- action(action(("join_war",X,S,T,P))).
postcondition(action(("liberate",S,T)), effect(unconditional), variable(("occupies",T,S)), value(variable(("occupies",T,S)), false)) :- action(action(("liberate",S,T))).
postcondition(action(("lift_sanctions",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
postcondition(action(("lift_sanctions",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
postcondition(action(("mediate",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate",M,S,T))).
postcondition(action(("mediate",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate",M,S,T))).
postcondition(action(("mediate_conflict",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
postcondition(action(("mediate_conflict",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
postcondition(action(("mobilize",A,T)), effect(unconditional), variable(("mobilized",A,T)), value(variable(("mobilized",A,T)), true)) :- action(action(("mobilize",A,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("demanded",S,T)), value(variable(("demanded",S,T)), false)) :- action(action(("negotiate",S,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("demanded",T,S)), value(variable(("demanded",T,S)), false)) :- action(action(("negotiate",S,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("negotiate",S,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("neutral",T,S)), value(variable(("neutral",T,S)), true)) :- action(action(("negotiate",S,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), false)) :- action(action(("negotiate",S,T))).
postcondition(action(("negotiate",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), false)) :- action(action(("negotiate",S,T))).
postcondition(action(("occupy",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("occupy",S,T,P))).
postcondition(action(("occupy",S,T,P)), effect(unconditional), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("occupy",S,T,P))).
postcondition(action(("offensive",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("offensive",S,T,P))).
postcondition(action(("open_investigation",X,S,T)), effect(unconditional), variable(("neutral",S,X)), value(variable(("neutral",S,X)), false)) :- action(action(("open_investigation",X,S,T))).
postcondition(action(("open_investigation",X,S,T)), effect(unconditional), variable(("neutral",X,S)), value(variable(("neutral",X,S)), false)) :- action(action(("open_investigation",X,S,T))).
postcondition(action(("open_investigation",X,S,T)), effect(unconditional), variable(("tense",S,X)), value(variable(("tense",S,X)), true)) :- action(action(("open_investigation",X,S,T))).
postcondition(action(("open_investigation",X,S,T)), effect(unconditional), variable(("tense",X,S)), value(variable(("tense",X,S)), true)) :- action(action(("open_investigation",X,S,T))).
postcondition(action(("press_demands",S,T)), effect(unconditional), variable(("demanded",S,T)), value(variable(("demanded",S,T)), true)) :- action(action(("press_demands",S,T))).
postcondition(action(("promise_reforms",G,P)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("promise_reforms",G,P))).
postcondition(action(("protest",P,G)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("protest",P,G))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("reject_mediation",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("reject_mediation",S,T))).
postcondition(action(("reject_mediation",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("reject_mediation",S,T))).
postcondition(action(("renounce_alliance",A,B)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("renounce_alliance",A,B))).
postcondition(action(("renounce_alliance",A,B)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), false)) :- action(action(("renounce_alliance",A,B))).
postcondition(action(("reward_reform",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("reward_reform",S,T,P))).
postcondition(action(("reward_reform",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("reward_reform",S,T,P))).
postcondition(action(("rise_up",P,G)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("rise_up",P,G))).
postcondition(action(("rise_up",P,G)), effect(unconditional), variable(("uprising",P,G)), value(variable(("uprising",P,G)), true)) :- action(action(("rise_up",P,G))).
postcondition(action(("sanction_dependent",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("sanction_dependent",S,T,P))).
postcondition(action(("sanction_dependent",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("sanction_dependent",S,T,P))).
postcondition(action(("sanction_dependent",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("sanction_dependent",S,T,P))).
postcondition(action(("sanction_dependent",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("sanction_dependent",S,T,P))).
postcondition(action(("sanction_supplier",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("sanction_supplier",S,T,P))).
postcondition(action(("sanction_supplier",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("sanction_supplier",S,T,P))).
postcondition(action(("sanction_supplier",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("sanction_supplier",S,T,P))).
postcondition(action(("sanction_supplier",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("sanction_supplier",S,T,P))).
postcondition(action(("skirmish",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("skirmish",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("allied",T,S)), value(variable(("allied",T,S)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), true)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), true)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("strike",S,T,P)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("strike",S,T,P))).
postcondition(action(("summit",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("summit",S,T))).
postcondition(action(("summit",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("summit",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), true)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), false)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), false)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("initiated",T,S)), value(variable(("initiated",T,S)), false)) :- action(action(("surrender",S,T))).
postcondition(action(("surrender",S,T)), effect(unconditional), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), false)) :- action(action(("surrender",S,T))).
postcondition(action(("sustain_ally",S,T,ADV)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("sustain_ally",S,T,ADV))).
postcondition(action(("targeted_sanctions",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("targeted_sanctions",S,T,P))).
postcondition(action(("targeted_sanctions",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("targeted_sanctions",S,T,P))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), true)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("withdraw",S,T,P)), effect(unconditional), variable(("occupies",S,T)), value(variable(("occupies",S,T)), false)) :- action(action(("withdraw",S,T,P))).
postcondition(action(("withdraw_relief",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("withdraw_relief",S,T,P))).
postcondition(action(("withdraw_relief",S,T,P)), effect(unconditional), variable(("occupies",S,T)), value(variable(("occupies",S,T)), false)) :- action(action(("withdraw_relief",S,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("hostile",G,T)), value(variable(("hostile",G,T)), true)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("hostile",T,G)), value(variable(("hostile",T,G)), true)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("in_conflict",G,T)), value(variable(("in_conflict",G,T)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("in_conflict",T,G)), value(variable(("in_conflict",T,G)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("initiated",G,T)), value(variable(("initiated",G,T)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("initiated",T,G)), value(variable(("initiated",T,G)), false)) :- action(action(("yield_to_pressure",G,T,P))).
precondition(action(("answer_appeal",S,T)), variable(("appealed",T,S)), value(variable(("appealed",T,S)), true)) :- action(action(("answer_appeal",S,T))).
precondition(action(("answer_appeal",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("answer_appeal",S,T))).
precondition(action(("answer_appeal",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("answer_appeal",S,T))).
precondition(action(("answer_appeal",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("answer_appeal",S,T))).
precondition(action(("answer_appeal",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), false)) :- action(action(("answer_appeal",S,T))).
precondition(action(("appeal_for_support",S,T,ADV)), variable(("appealed",S,T)), value(variable(("appealed",S,T)), false)) :- action(action(("appeal_for_support",S,T,ADV))).
precondition(action(("appeal_for_support",S,T,ADV)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("appeal_for_support",S,T,ADV))).
precondition(action(("appeal_for_support",S,T,ADV)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("appeal_for_support",S,T,ADV))).
precondition(action(("arm_ally",S,T,ADV)), variable(("allied",S,ADV)), value(variable(("allied",S,ADV)), false)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_ally",S,T,ADV)), variable(("allied",S,T)), value(variable(("allied",S,T)), true)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_ally",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), false)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("allied",S,ADV)), value(variable(("allied",S,ADV)), false)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), false)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("arm_partner",S,T,ADV)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("arm_partner",S,T,ADV))).
precondition(action(("attack",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("attack",S,T,P))).
precondition(action(("attack",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("attack",S,T,P))).
precondition(action(("back_ally",X,S,T)), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally",X,S,T)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally",X,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("back_ally",X,S,T))).
precondition(action(("backslide",G,P)), variable(("reformed",G)), value(variable(("reformed",G)), true)) :- action(action(("backslide",G,P))).
precondition(action(("ceasefire",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("ceasefire",S,T))).
precondition(action(("ceasefire",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("ceasefire",S,T))).
precondition(action(("concede",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("concede",G,P))).
precondition(action(("concede_demand",S,T)), variable(("demanded",T,S)), value(variable(("demanded",T,S)), true)) :- action(action(("concede_demand",S,T))).
precondition(action(("concede_demand",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("concede_demand",S,T))).
precondition(action(("concede_under_duress",S,T)), variable(("demanded",T,S)), value(variable(("demanded",T,S)), true)) :- action(action(("concede_under_duress",S,T))).
precondition(action(("concede_under_duress",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("concede_under_duress",S,T))).
precondition(action(("condemn",S,G,P)), variable(("neutral",S,G)), value(variable(("neutral",S,G)), true)) :- action(action(("condemn",S,G,P))).
precondition(action(("condemn",S,G,P)), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("condemn",S,G,P))).
precondition(action(("condemn_aggression",X,S,T)), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("condemn_aggression",X,S,T)), variable(("hostile",X,T)), value(variable(("hostile",X,T)), false)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("condemn_aggression",X,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("condemn_aggression",X,S,T)), variable(("in_conflict",X,T)), value(variable(("in_conflict",X,T)), false)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("condemn_aggression",X,S,T)), variable(("initiated",T,S)), value(variable(("initiated",T,S)), false)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("condemn_aggression",X,S,T)), variable(("neutral",X,S)), value(variable(("neutral",X,S)), true)) :- action(action(("condemn_aggression",X,S,T))).
precondition(action(("consult",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("consult",S,T))).
precondition(action(("counter_sanctions",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("counter_sanctions",S,T))).
precondition(action(("counter_sanctions",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("counter_sanctions",S,T))).
precondition(action(("counter_sanctions",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), true)) :- action(action(("counter_sanctions",S,T))).
precondition(action(("covert_op",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("covert_op",S,T,P))).
precondition(action(("crackdown",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("crackdown",G,P))).
precondition(action(("crush_uprising",G,P)), variable(("uprising",P,G)), value(variable(("uprising",P,G)), true)) :- action(action(("crush_uprising",G,P))).
precondition(action(("cut_aid",S,T)), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("cut_aid",S,T))).
precondition(action(("cut_ties",S,T)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("cut_ties",S,T))).
precondition(action(("deescalate",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("deescalate",S,T))).
precondition(action(("deescalate",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("deescalate",S,T))).
precondition(action(("deescalate",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("deescalate",S,T))).
precondition(action(("deescalate_relief",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("deescalate_relief",S,T,P))).
precondition(action(("deescalate_relief",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("deescalate_relief",S,T,P))).
precondition(action(("deescalate_relief",S,T,P)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("deescalate_relief",S,T,P))).
precondition(action(("defect_to",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("defect_to",A,B,C))).
precondition(action(("defect_to",A,B,C)), variable(("allied",A,C)), value(variable(("allied",A,C)), false)) :- action(action(("defect_to",A,B,C))).
precondition(action(("defect_to",A,B,C)), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), false)) :- action(action(("defect_to",A,B,C))).
precondition(action(("defect_to",A,B,C)), variable(("neutral",A,C)), value(variable(("neutral",A,C)), true)) :- action(action(("defect_to",A,B,C))).
precondition(action(("defect_to",A,B,C)), variable(("partners",A,C)), value(variable(("partners",A,C)), true)) :- action(action(("defect_to",A,B,C))).
precondition(action(("demand",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("demand",S,T))).
precondition(action(("demobilize",A,T)), variable(("mobilized",A,T)), value(variable(("mobilized",A,T)), true)) :- action(action(("demobilize",A,T))).
precondition(action(("divert",G,T,P)), variable(("allied",G,T)), value(variable(("allied",G,T)), false)) :- action(action(("divert",G,T,P))).
precondition(action(("divert",G,T,P)), variable(("neutral",G,T)), value(variable(("neutral",G,T)), true)) :- action(action(("divert",G,T,P))).
precondition(action(("divert",G,T,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("divert",G,T,P))).
precondition(action(("ease_repression",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("ease_repression",G,P))).
precondition(action(("ease_repression",G,P)), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("ease_repression",G,P))).
precondition(action(("ease_repression",G,P)), variable(("uprising",P,G)), value(variable(("uprising",P,G)), false)) :- action(action(("ease_repression",G,P))).
precondition(action(("expel_diplomats",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("expel_diplomats",S,T))).
precondition(action(("exploit_occupation",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("exploit_occupation",S,T,P))).
precondition(action(("forge_ties",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("form_alliance",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("sanctions",A,B)), value(variable(("sanctions",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("sanctions",B,A)), value(variable(("sanctions",B,A)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("government_falls",G,P)), variable(("uprising",P,G)), value(variable(("uprising",P,G)), true)) :- action(action(("government_falls",G,P))).
precondition(action(("impose_sanctions",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
precondition(action(("impose_sanctions",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("mobilized",X,S)), value(variable(("mobilized",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("liberate",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("liberate",S,T))).
precondition(action(("liberate",S,T)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("liberate",S,T))).
precondition(action(("liberate",S,T)), variable(("occupies",T,S)), value(variable(("occupies",T,S)), true)) :- action(action(("liberate",S,T))).
precondition(action(("lift_sanctions",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
precondition(action(("lift_sanctions",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
precondition(action(("lift_sanctions",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("lift_sanctions",S,T,P))).
precondition(action(("mediate",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate",M,S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mobilize",A,T)), variable(("hostile",A,T)), value(variable(("hostile",A,T)), true)) :- action(action(("mobilize",A,T))).
precondition(action(("mobilize",A,T)), variable(("mobilized",A,T)), value(variable(("mobilized",A,T)), false)) :- action(action(("mobilize",A,T))).
precondition(action(("negotiate",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("negotiate",S,T))).
precondition(action(("negotiate",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("negotiate",S,T))).
precondition(action(("occupy",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("occupy",S,T,P))).
precondition(action(("occupy",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("occupy",S,T,P))).
precondition(action(("occupy",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), false)) :- action(action(("occupy",S,T,P))).
precondition(action(("offensive",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("offensive",S,T,P))).
precondition(action(("offensive",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("offensive",S,T,P))).
precondition(action(("open_investigation",X,S,T)), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("open_investigation",X,S,T)), variable(("hostile",X,T)), value(variable(("hostile",X,T)), false)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("open_investigation",X,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("open_investigation",X,S,T)), variable(("in_conflict",X,T)), value(variable(("in_conflict",X,T)), false)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("open_investigation",X,S,T)), variable(("initiated",S,T)), value(variable(("initiated",S,T)), true)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("open_investigation",X,S,T)), variable(("neutral",X,S)), value(variable(("neutral",X,S)), true)) :- action(action(("open_investigation",X,S,T))).
precondition(action(("press_demands",S,T)), variable(("demanded",S,T)), value(variable(("demanded",S,T)), false)) :- action(action(("press_demands",S,T))).
precondition(action(("promise_reforms",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("promise_reforms",G,P))).
precondition(action(("protest",P,G)), variable(("discontent",P,G)), value(variable(("discontent",P,G)), true)) :- action(action(("protest",P,G))).
precondition(action(("provide_aid",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("reject_mediation",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("reject_mediation",S,T))).
precondition(action(("reject_mediation",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("reject_mediation",S,T))).
precondition(action(("renounce_alliance",A,B)), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
precondition(action(("renounce_alliance",A,B)), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), false)) :- action(action(("renounce_alliance",A,B))).
precondition(action(("reward_reform",S,T,P)), variable(("reformed",T)), value(variable(("reformed",T)), true)) :- action(action(("reward_reform",S,T,P))).
precondition(action(("reward_reform",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("reward_reform",S,T,P))).
precondition(action(("rise_up",P,G)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("rise_up",P,G))).
precondition(action(("rise_up",P,G)), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("rise_up",P,G))).
precondition(action(("sanction_dependent",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("sanction_dependent",S,T,P))).
precondition(action(("sanction_dependent",S,T,P)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("sanction_dependent",S,T,P))).
precondition(action(("sanction_dependent",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("sanction_dependent",S,T,P))).
precondition(action(("sanction_supplier",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("sanction_supplier",S,T,P))).
precondition(action(("sanction_supplier",S,T,P)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("sanction_supplier",S,T,P))).
precondition(action(("sanction_supplier",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("sanction_supplier",S,T,P))).
precondition(action(("skirmish",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("skirmish",S,T,P))).
precondition(action(("strike",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("strike",S,T,P))).
precondition(action(("strike",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("strike",S,T,P))).
precondition(action(("summit",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("summit",S,T))).
precondition(action(("summit",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("summit",S,T))).
precondition(action(("surrender",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("surrender",S,T))).
precondition(action(("sustain_ally",S,T,ADV)), variable(("allied",S,ADV)), value(variable(("allied",S,ADV)), false)) :- action(action(("sustain_ally",S,T,ADV))).
precondition(action(("sustain_ally",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("sustain_ally",S,T,ADV))).
precondition(action(("sustain_ally",S,T,ADV)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("sustain_ally",S,T,ADV))).
precondition(action(("targeted_sanctions",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("targeted_sanctions",S,T,P))).
precondition(action(("targeted_sanctions",S,T,P)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("targeted_sanctions",S,T,P))).
precondition(action(("threaten",S,T)), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("threaten",S,T))).
precondition(action(("threaten",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("threaten",S,T))).
precondition(action(("withdraw",S,T,P)), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("withdraw",S,T,P))).
precondition(action(("withdraw",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("withdraw",S,T,P))).
precondition(action(("withdraw",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("withdraw",S,T,P))).
precondition(action(("withdraw_relief",S,T,P)), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("withdraw_relief",S,T,P))).
precondition(action(("withdraw_relief",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("withdraw_relief",S,T,P))).
precondition(action(("withdraw_relief",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("withdraw_relief",S,T,P))).
precondition(action(("yield_to_pressure",G,T,P)), variable(("in_conflict",G,T)), value(variable(("in_conflict",G,T)), true)) :- action(action(("yield_to_pressure",G,T,P))).
precondition(action(("yield_to_pressure",G,T,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("yield_to_pressure",G,T,P))).
type(type("country")).
type(type("group")).
variable(variable(("adjacent",A,B))) :- has(A, type("country")), has(B, type("country")).
variable(variable(("aid",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("allied",A,B))) :- has(A, type("country")), has(B, type("country")).
variable(variable(("appealed",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("demanded",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("dependent",A,B))) :- has(A, type("country")), has(B, type("country")).
variable(variable(("discontent",P,G))) :- has(P, type("group")), has(G, type("country")).
variable(variable(("economy",C))) :- has(C, type("country")).
variable(variable(("fresh_alliance",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("hostile",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("in_conflict",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("initiated",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("major_power",C))) :- has(C, type("country")).
variable(variable(("mobilized",A,T))) :- has(A, type("country")), has(T, type("country")).
variable(variable(("neutral",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("occupies",A,B))) :- has(A, type("country")), has(B, type("country")).
variable(variable(("partners",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("population_of",P,G))) :- has(P, type("group")), has(G, type("country")).
variable(variable(("protesting",P,G))) :- has(P, type("group")), has(G, type("country")).
variable(variable(("reformed",G))) :- has(G, type("country")).
variable(variable(("repressed",P,G))) :- has(P, type("group")), has(G, type("country")).
variable(variable(("revisionist",C))) :- has(C, type("country")).
variable(variable(("sanctions",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("strike_reach",C))) :- has(C, type("country")).
variable(variable(("talks",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("tense",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("uprising",P,G))) :- has(P, type("group")), has(G, type("country")).

%% ------- driver facts (observed counts, option facts) -------
observable(@q("answer-appeal"), "07", @q("dyadic")).
observable(@q("appeal-for-support"), "02", @q("dyadic")).
observable(@q("arm-ally"), "07", @q("dyadic")).
observable(@q("arm-partner"), "07", @q("dyadic")).
observable(@q("atrocity"), "20", @q("dyadic")).
observable(@q("attack"), "19", @q("dyadic")).
observable(@q("back-ally"), "15", @q("dyadic")).
observable(@q("backslide"), "17", @q("country-pop")).
observable(@q("ceasefire"), "08", @q("dyadic")).
observable(@q("concede"), "08", @q("country-pop")).
observable(@q("concede-demand"), "08", @q("dyadic")).
observable(@q("concede-under-duress"), "08", @q("dyadic")).
observable(@q("condemn"), "11", @q("dyadic")).
observable(@q("condemn-aggression"), "11", @q("dyadic")).
observable(@q("consult"), "04", @q("dyadic")).
observable(@q("counter-sanctions"), "17", @q("dyadic")).
observable(@q("covert-op"), "18", @q("dyadic")).
observable(@q("crackdown"), "17", @q("country-pop")).
observable(@q("crush-uprising"), "17", @q("country-pop")).
observable(@q("cut-aid"), "16", @q("dyadic")).
observable(@q("cut-ties"), "16", @q("dyadic")).
observable(@q("deescalate"), "08", @q("dyadic")).
observable(@q("deescalate-relief"), "08", @q("dyadic")).
observable(@q("defect-to"), "16", @q("dyadic")).
observable(@q("demand"), "10", @q("dyadic")).
observable(@q("demobilize"), "08", @q("front")).
observable(@q("divert"), "10", @q("dyadic")).
observable(@q("ease-repression"), "08", @q("country-pop")).
observable(@q("expel-diplomats"), "16", @q("dyadic")).
observable(@q("exploit-occupation"), "17", @q("dyadic")).
observable(@q("forge-ties"), "06", @q("dyadic")).
observable(@q("form-alliance"), "05", @q("dyadic")).
observable(@q("government-falls"), "14", @q("country-pop")).
observable(@q("impose-sanctions"), "17", @q("dyadic")).
observable(@q("join-war"), "19", @q("dyadic")).
observable(@q("liberate"), "19", @q("dyadic")).
observable(@q("lift-sanctions"), "08", @q("dyadic")).
observable(@q("mediate"), "04", @q("dyadic")).
observable(@q("mediate-conflict"), "04", @q("dyadic")).
observable(@q("mobilize"), "15", @q("front")).
observable(@q("negotiate"), "05", @q("dyadic")).
observable(@q("occupy"), "19", @q("dyadic")).
observable(@q("offensive"), "19", @q("dyadic")).
observable(@q("open-investigation"), "09", @q("dyadic")).
observable(@q("press-demands"), "10", @q("dyadic")).
observable(@q("promise-reforms"), "01", @q("country-pop")).
observable(@q("protest"), "14", @q("pop-country")).
observable(@q("provide-aid"), "07", @q("dyadic")).
observable(@q("recover"), "06", @q("solo")).
observable(@q("reject-mediation"), "12", @q("dyadic")).
observable(@q("renounce-alliance"), "16", @q("dyadic")).
observable(@q("reward-reform"), "08", @q("dyadic")).
observable(@q("rise-up"), "14", @q("pop-country")).
observable(@q("sanction-dependent"), "17", @q("dyadic")).
observable(@q("sanction-supplier"), "17", @q("dyadic")).
observable(@q("skirmish"), "19", @q("dyadic")).
observable(@q("strike"), "19", @q("dyadic")).
observable(@q("summit"), "03", @q("dyadic")).
observable(@q("surrender"), "08", @q("dyadic")).
observable(@q("sustain-ally"), "07", @q("dyadic")).
observable(@q("targeted-sanctions"), "17", @q("dyadic")).
observable(@q("threaten"), "13f", @q("dyadic")).
observable(@q("withdraw"), "08", @q("dyadic")).
observable(@q("withdraw-relief"), "08", @q("dyadic")).
observable(@q("yield-to-pressure"), "08", @q("dyadic")).
escalationLevel(@q("arm-ally"), 2).
escalationLevel(@q("arm-partner"), 2).
escalationLevel(@q("atrocity"), 4).
escalationLevel(@q("attack"), 4).
escalationLevel(@q("backslide"), 1).
escalationLevel(@q("counter-sanctions"), 2).
escalationLevel(@q("covert-op"), 3).
escalationLevel(@q("crackdown"), 2).
escalationLevel(@q("crush-uprising"), 4).
escalationLevel(@q("cut-aid"), 2).
escalationLevel(@q("cut-ties"), 2).
escalationLevel(@q("defect-to"), 1).
escalationLevel(@q("demand"), 2).
escalationLevel(@q("divert"), 1).
escalationLevel(@q("expel-diplomats"), 2).
escalationLevel(@q("exploit-occupation"), 2).
escalationLevel(@q("impose-sanctions"), 2).
escalationLevel(@q("join-war"), 4).
escalationLevel(@q("liberate"), 4).
escalationLevel(@q("mobilize"), 2).
escalationLevel(@q("occupy"), 4).
escalationLevel(@q("offensive"), 4).
escalationLevel(@q("press-demands"), 2).
escalationLevel(@q("reject-mediation"), 1).
escalationLevel(@q("renounce-alliance"), 1).
escalationLevel(@q("sanction-dependent"), 2).
escalationLevel(@q("sanction-supplier"), 2).
escalationLevel(@q("skirmish"), 3).
escalationLevel(@q("strike"), 4).
escalationLevel(@q("targeted-sanctions"), 2).
escalationLevel(@q("threaten"), 2).
severity(@q("atrocity"), 6).
severity(@q("attack"), 2).
severity(@q("backslide"), 1).
severity(@q("ceasefire"), 1).
severity(@q("concede-demand"), 4).
severity(@q("concede-under-duress"), 4).
severity(@q("crush-uprising"), 3).
severity(@q("cut-ties"), 1).
severity(@q("defect-to"), 4).
severity(@q("exploit-occupation"), 1).
severity(@q("form-alliance"), 2).
severity(@q("government-falls"), 6).
severity(@q("join-war"), 4).
severity(@q("liberate"), 2).
severity(@q("lift-sanctions"), 1).
severity(@q("occupy"), 3).
severity(@q("offensive"), 1).
severity(@q("provide-aid"), 1).
severity(@q("renounce-alliance"), 2).
severity(@q("reward-reform"), 1).
severity(@q("rise-up"), 2).
severity(@q("strike"), 3).
severity(@q("surrender"), 5).
severity(@q("sustain-ally"), 1).
severity(@q("yield-to-pressure"), 2).
observed(constant(@q("china")), constant(@q("china")), "01", 815).
observed(constant(@q("china")), constant(@q("china")), "02", 272).
observed(constant(@q("china")), constant(@q("china")), "03", 274).
observed(constant(@q("china")), constant(@q("china")), "04", 1050).
observed(constant(@q("china")), constant(@q("china")), "05", 400).
observed(constant(@q("china")), constant(@q("china")), "06", 202).
observed(constant(@q("china")), constant(@q("china")), "07", 200).
observed(constant(@q("china")), constant(@q("china")), "08", 126).
observed(constant(@q("china")), constant(@q("china")), "09", 94).
observed(constant(@q("china")), constant(@q("china")), "10", 44).
observed(constant(@q("china")), constant(@q("china")), "11", 361).
observed(constant(@q("china")), constant(@q("china")), "12", 130).
observed(constant(@q("china")), constant(@q("china")), "13", 124).
observed(constant(@q("china")), constant(@q("china")), "13f", 13).
observed(constant(@q("china")), constant(@q("china")), "14", 50).
observed(constant(@q("china")), constant(@q("china")), "15", 102).
observed(constant(@q("china")), constant(@q("china")), "16", 108).
observed(constant(@q("china")), constant(@q("china")), "17", 137).
observed(constant(@q("china")), constant(@q("china")), "18", 55).
observed(constant(@q("china")), constant(@q("china")), "19", 238).
observed(constant(@q("china")), constant(@q("iran")), "01", 6).
observed(constant(@q("china")), constant(@q("iran")), "02", 8).
observed(constant(@q("china")), constant(@q("iran")), "03", 3).
observed(constant(@q("china")), constant(@q("iran")), "04", 15).
observed(constant(@q("china")), constant(@q("iran")), "05", 3).
observed(constant(@q("china")), constant(@q("iran")), "06", 2).
observed(constant(@q("china")), constant(@q("iran")), "13", 4).
observed(constant(@q("china")), constant(@q("israel")), "01", 10).
observed(constant(@q("china")), constant(@q("israel")), "02", 4).
observed(constant(@q("china")), constant(@q("israel")), "04", 2).
observed(constant(@q("china")), constant(@q("israel")), "05", 3).
observed(constant(@q("china")), constant(@q("israel")), "09", 2).
observed(constant(@q("china")), constant(@q("israel")), "11", 34).
observed(constant(@q("china")), constant(@q("israel")), "12", 8).
observed(constant(@q("china")), constant(@q("israel")), "19", 1).
observed(constant(@q("china")), constant(@q("russia")), "01", 30).
observed(constant(@q("china")), constant(@q("russia")), "02", 7).
observed(constant(@q("china")), constant(@q("russia")), "03", 15).
observed(constant(@q("china")), constant(@q("russia")), "04", 67).
observed(constant(@q("china")), constant(@q("russia")), "05", 52).
observed(constant(@q("china")), constant(@q("russia")), "06", 4).
observed(constant(@q("china")), constant(@q("russia")), "07", 4).
observed(constant(@q("china")), constant(@q("russia")), "10", 2).
observed(constant(@q("china")), constant(@q("russia")), "11", 19).
observed(constant(@q("china")), constant(@q("russia")), "13", 11).
observed(constant(@q("china")), constant(@q("russia")), "15", 1).
observed(constant(@q("china")), constant(@q("russia")), "16", 1).
observed(constant(@q("china")), constant(@q("russia")), "17", 4).
observed(constant(@q("china")), constant(@q("russia")), "19", 5).
observed(constant(@q("china")), constant(@q("ukraine")), "01", 5).
observed(constant(@q("china")), constant(@q("ukraine")), "02", 4).
observed(constant(@q("china")), constant(@q("ukraine")), "03", 3).
observed(constant(@q("china")), constant(@q("ukraine")), "04", 10).
observed(constant(@q("china")), constant(@q("ukraine")), "05", 7).
observed(constant(@q("china")), constant(@q("ukraine")), "08", 3).
observed(constant(@q("china")), constant(@q("ukraine")), "15", 1).
observed(constant(@q("china")), constant(@q("ukraine")), "19", 3).
observed(constant(@q("china")), constant(@q("united-states")), "01", 85).
observed(constant(@q("china")), constant(@q("united-states")), "02", 46).
observed(constant(@q("china")), constant(@q("united-states")), "03", 37).
observed(constant(@q("china")), constant(@q("united-states")), "04", 147).
observed(constant(@q("china")), constant(@q("united-states")), "05", 37).
observed(constant(@q("china")), constant(@q("united-states")), "06", 59).
observed(constant(@q("china")), constant(@q("united-states")), "07", 15).
observed(constant(@q("china")), constant(@q("united-states")), "08", 17).
observed(constant(@q("china")), constant(@q("united-states")), "09", 6).
observed(constant(@q("china")), constant(@q("united-states")), "10", 24).
observed(constant(@q("china")), constant(@q("united-states")), "11", 70).
observed(constant(@q("china")), constant(@q("united-states")), "12", 19).
observed(constant(@q("china")), constant(@q("united-states")), "13", 17).
observed(constant(@q("china")), constant(@q("united-states")), "13f", 1).
observed(constant(@q("china")), constant(@q("united-states")), "15", 5).
observed(constant(@q("china")), constant(@q("united-states")), "16", 23).
observed(constant(@q("china")), constant(@q("united-states")), "17", 22).
observed(constant(@q("china")), constant(@q("united-states")), "18", 2).
observed(constant(@q("china")), constant(@q("united-states")), "19", 16).
observed(constant(@q("iran")), constant(@q("china")), "03", 3).
observed(constant(@q("iran")), constant(@q("china")), "04", 15).
observed(constant(@q("iran")), constant(@q("china")), "05", 4).
observed(constant(@q("iran")), constant(@q("china")), "06", 2).
observed(constant(@q("iran")), constant(@q("china")), "07", 1).
observed(constant(@q("iran")), constant(@q("china")), "11", 1).
observed(constant(@q("iran")), constant(@q("china")), "17", 2).
observed(constant(@q("iran")), constant(@q("iran")), "01", 305).
observed(constant(@q("iran")), constant(@q("iran")), "02", 59).
observed(constant(@q("iran")), constant(@q("iran")), "03", 52).
observed(constant(@q("iran")), constant(@q("iran")), "04", 221).
observed(constant(@q("iran")), constant(@q("iran")), "05", 96).
observed(constant(@q("iran")), constant(@q("iran")), "06", 23).
observed(constant(@q("iran")), constant(@q("iran")), "07", 21).
observed(constant(@q("iran")), constant(@q("iran")), "08", 44).
observed(constant(@q("iran")), constant(@q("iran")), "09", 37).
observed(constant(@q("iran")), constant(@q("iran")), "10", 13).
observed(constant(@q("iran")), constant(@q("iran")), "11", 96).
observed(constant(@q("iran")), constant(@q("iran")), "12", 75).
observed(constant(@q("iran")), constant(@q("iran")), "13", 77).
observed(constant(@q("iran")), constant(@q("iran")), "13f", 31).
observed(constant(@q("iran")), constant(@q("iran")), "14", 37).
observed(constant(@q("iran")), constant(@q("iran")), "15", 5).
observed(constant(@q("iran")), constant(@q("iran")), "16", 21).
observed(constant(@q("iran")), constant(@q("iran")), "17", 71).
observed(constant(@q("iran")), constant(@q("iran")), "18", 49).
observed(constant(@q("iran")), constant(@q("iran")), "19", 108).
observed(constant(@q("iran")), constant(@q("israel")), "01", 85).
observed(constant(@q("iran")), constant(@q("israel")), "02", 45).
observed(constant(@q("iran")), constant(@q("israel")), "03", 36).
observed(constant(@q("iran")), constant(@q("israel")), "04", 149).
observed(constant(@q("iran")), constant(@q("israel")), "05", 35).
observed(constant(@q("iran")), constant(@q("israel")), "06", 3).
observed(constant(@q("iran")), constant(@q("israel")), "07", 2).
observed(constant(@q("iran")), constant(@q("israel")), "08", 19).
observed(constant(@q("iran")), constant(@q("israel")), "09", 11).
observed(constant(@q("iran")), constant(@q("israel")), "10", 18).
observed(constant(@q("iran")), constant(@q("israel")), "11", 79).
observed(constant(@q("iran")), constant(@q("israel")), "12", 37).
observed(constant(@q("iran")), constant(@q("israel")), "13", 42).
observed(constant(@q("iran")), constant(@q("israel")), "13f", 21).
observed(constant(@q("iran")), constant(@q("israel")), "14", 1).
observed(constant(@q("iran")), constant(@q("israel")), "15", 2).
observed(constant(@q("iran")), constant(@q("israel")), "16", 2).
observed(constant(@q("iran")), constant(@q("israel")), "17", 32).
observed(constant(@q("iran")), constant(@q("israel")), "18", 3).
observed(constant(@q("iran")), constant(@q("israel")), "19", 78).
observed(constant(@q("iran")), constant(@q("russia")), "01", 6).
observed(constant(@q("iran")), constant(@q("russia")), "02", 5).
observed(constant(@q("iran")), constant(@q("russia")), "03", 7).
observed(constant(@q("iran")), constant(@q("russia")), "04", 43).
observed(constant(@q("iran")), constant(@q("russia")), "05", 18).
observed(constant(@q("iran")), constant(@q("russia")), "06", 9).
observed(constant(@q("iran")), constant(@q("russia")), "08", 2).
observed(constant(@q("iran")), constant(@q("russia")), "10", 1).
observed(constant(@q("iran")), constant(@q("russia")), "11", 4).
observed(constant(@q("iran")), constant(@q("russia")), "13", 3).
observed(constant(@q("iran")), constant(@q("russia")), "16", 3).
observed(constant(@q("iran")), constant(@q("russia")), "19", 4).
observed(constant(@q("iran")), constant(@q("ukraine")), "01", 1).
observed(constant(@q("iran")), constant(@q("ukraine")), "04", 11).
observed(constant(@q("iran")), constant(@q("ukraine")), "05", 2).
observed(constant(@q("iran")), constant(@q("ukraine")), "10", 1).
observed(constant(@q("iran")), constant(@q("ukraine")), "11", 4).
observed(constant(@q("iran")), constant(@q("ukraine")), "13", 2).
observed(constant(@q("iran")), constant(@q("united-states")), "01", 46).
observed(constant(@q("iran")), constant(@q("united-states")), "02", 33).
observed(constant(@q("iran")), constant(@q("united-states")), "03", 26).
observed(constant(@q("iran")), constant(@q("united-states")), "04", 131).
observed(constant(@q("iran")), constant(@q("united-states")), "05", 34).
observed(constant(@q("iran")), constant(@q("united-states")), "07", 1).
observed(constant(@q("iran")), constant(@q("united-states")), "08", 6).
observed(constant(@q("iran")), constant(@q("united-states")), "09", 7).
observed(constant(@q("iran")), constant(@q("united-states")), "11", 23).
observed(constant(@q("iran")), constant(@q("united-states")), "12", 7).
observed(constant(@q("iran")), constant(@q("united-states")), "13", 18).
observed(constant(@q("iran")), constant(@q("united-states")), "13f", 7).
observed(constant(@q("iran")), constant(@q("united-states")), "14", 2).
observed(constant(@q("iran")), constant(@q("united-states")), "15", 2).
observed(constant(@q("iran")), constant(@q("united-states")), "16", 5).
observed(constant(@q("iran")), constant(@q("united-states")), "17", 5).
observed(constant(@q("iran")), constant(@q("united-states")), "18", 10).
observed(constant(@q("iran")), constant(@q("united-states")), "19", 31).
observed(constant(@q("israel")), constant(@q("china")), "02", 3).
observed(constant(@q("israel")), constant(@q("china")), "04", 2).
observed(constant(@q("israel")), constant(@q("china")), "05", 1).
observed(constant(@q("israel")), constant(@q("china")), "09", 3).
observed(constant(@q("israel")), constant(@q("china")), "11", 6).
observed(constant(@q("israel")), constant(@q("china")), "19", 1).
observed(constant(@q("israel")), constant(@q("iran")), "01", 99).
observed(constant(@q("israel")), constant(@q("iran")), "02", 55).
observed(constant(@q("israel")), constant(@q("iran")), "03", 56).
observed(constant(@q("israel")), constant(@q("iran")), "04", 142).
observed(constant(@q("israel")), constant(@q("iran")), "05", 21).
observed(constant(@q("israel")), constant(@q("iran")), "06", 2).
observed(constant(@q("israel")), constant(@q("iran")), "08", 17).
observed(constant(@q("israel")), constant(@q("iran")), "09", 39).
observed(constant(@q("israel")), constant(@q("iran")), "10", 2).
observed(constant(@q("israel")), constant(@q("iran")), "11", 58).
observed(constant(@q("israel")), constant(@q("iran")), "12", 13).
observed(constant(@q("israel")), constant(@q("iran")), "13", 53).
observed(constant(@q("israel")), constant(@q("iran")), "13f", 30).
observed(constant(@q("israel")), constant(@q("iran")), "16", 3).
observed(constant(@q("israel")), constant(@q("iran")), "17", 30).
observed(constant(@q("israel")), constant(@q("iran")), "18", 3).
observed(constant(@q("israel")), constant(@q("iran")), "19", 148).
observed(constant(@q("israel")), constant(@q("israel")), "01", 861).
observed(constant(@q("israel")), constant(@q("israel")), "02", 340).
observed(constant(@q("israel")), constant(@q("israel")), "03", 329).
observed(constant(@q("israel")), constant(@q("israel")), "04", 1137).
observed(constant(@q("israel")), constant(@q("israel")), "05", 534).
observed(constant(@q("israel")), constant(@q("israel")), "06", 66).
observed(constant(@q("israel")), constant(@q("israel")), "07", 136).
observed(constant(@q("israel")), constant(@q("israel")), "08", 229).
observed(constant(@q("israel")), constant(@q("israel")), "09", 124).
observed(constant(@q("israel")), constant(@q("israel")), "10", 91).
observed(constant(@q("israel")), constant(@q("israel")), "11", 428).
observed(constant(@q("israel")), constant(@q("israel")), "12", 223).
observed(constant(@q("israel")), constant(@q("israel")), "13", 96).
observed(constant(@q("israel")), constant(@q("israel")), "13f", 85).
observed(constant(@q("israel")), constant(@q("israel")), "14", 54).
observed(constant(@q("israel")), constant(@q("israel")), "15", 47).
observed(constant(@q("israel")), constant(@q("israel")), "16", 59).
observed(constant(@q("israel")), constant(@q("israel")), "17", 280).
observed(constant(@q("israel")), constant(@q("israel")), "18", 199).
observed(constant(@q("israel")), constant(@q("israel")), "19", 781).
observed(constant(@q("israel")), constant(@q("israel")), "20", 22).
observed(constant(@q("israel")), constant(@q("russia")), "01", 5).
observed(constant(@q("israel")), constant(@q("russia")), "02", 2).
observed(constant(@q("israel")), constant(@q("russia")), "03", 2).
observed(constant(@q("israel")), constant(@q("russia")), "04", 31).
observed(constant(@q("israel")), constant(@q("russia")), "05", 6).
observed(constant(@q("israel")), constant(@q("russia")), "08", 1).
observed(constant(@q("israel")), constant(@q("russia")), "10", 1).
observed(constant(@q("israel")), constant(@q("russia")), "11", 1).
observed(constant(@q("israel")), constant(@q("russia")), "18", 2).
observed(constant(@q("israel")), constant(@q("russia")), "19", 3).
observed(constant(@q("israel")), constant(@q("ukraine")), "01", 5).
observed(constant(@q("israel")), constant(@q("ukraine")), "02", 3).
observed(constant(@q("israel")), constant(@q("ukraine")), "03", 14).
observed(constant(@q("israel")), constant(@q("ukraine")), "04", 44).
observed(constant(@q("israel")), constant(@q("ukraine")), "05", 10).
observed(constant(@q("israel")), constant(@q("ukraine")), "07", 1).
observed(constant(@q("israel")), constant(@q("ukraine")), "10", 1).
observed(constant(@q("israel")), constant(@q("ukraine")), "11", 11).
observed(constant(@q("israel")), constant(@q("ukraine")), "12", 2).
observed(constant(@q("israel")), constant(@q("ukraine")), "13f", 4).
observed(constant(@q("israel")), constant(@q("ukraine")), "19", 4).
observed(constant(@q("israel")), constant(@q("united-states")), "01", 148).
observed(constant(@q("israel")), constant(@q("united-states")), "02", 65).
observed(constant(@q("israel")), constant(@q("united-states")), "03", 174).
observed(constant(@q("israel")), constant(@q("united-states")), "04", 616).
observed(constant(@q("israel")), constant(@q("united-states")), "05", 49).
observed(constant(@q("israel")), constant(@q("united-states")), "06", 9).
observed(constant(@q("israel")), constant(@q("united-states")), "07", 16).
observed(constant(@q("israel")), constant(@q("united-states")), "08", 30).
observed(constant(@q("israel")), constant(@q("united-states")), "09", 1).
observed(constant(@q("israel")), constant(@q("united-states")), "10", 10).
observed(constant(@q("israel")), constant(@q("united-states")), "11", 36).
observed(constant(@q("israel")), constant(@q("united-states")), "12", 19).
observed(constant(@q("israel")), constant(@q("united-states")), "13", 13).
observed(constant(@q("israel")), constant(@q("united-states")), "13f", 6).
observed(constant(@q("israel")), constant(@q("united-states")), "14", 4).
observed(constant(@q("israel")), constant(@q("united-states")), "16", 7).
observed(constant(@q("israel")), constant(@q("united-states")), "17", 27).
observed(constant(@q("israel")), constant(@q("united-states")), "18", 6).
observed(constant(@q("israel")), constant(@q("united-states")), "19", 58).
observed(constant(@q("russia")), constant(@q("china")), "01", 8).
observed(constant(@q("russia")), constant(@q("china")), "03", 13).
observed(constant(@q("russia")), constant(@q("china")), "04", 64).
observed(constant(@q("russia")), constant(@q("china")), "05", 37).
observed(constant(@q("russia")), constant(@q("china")), "06", 8).
observed(constant(@q("russia")), constant(@q("china")), "07", 3).
observed(constant(@q("russia")), constant(@q("china")), "10", 4).
observed(constant(@q("russia")), constant(@q("china")), "11", 19).
observed(constant(@q("russia")), constant(@q("china")), "13", 2).
observed(constant(@q("russia")), constant(@q("china")), "14", 2).
observed(constant(@q("russia")), constant(@q("china")), "16", 4).
observed(constant(@q("russia")), constant(@q("china")), "18", 3).
observed(constant(@q("russia")), constant(@q("china")), "19", 6).
observed(constant(@q("russia")), constant(@q("iran")), "01", 26).
observed(constant(@q("russia")), constant(@q("iran")), "02", 12).
observed(constant(@q("russia")), constant(@q("iran")), "03", 5).
observed(constant(@q("russia")), constant(@q("iran")), "04", 39).
observed(constant(@q("russia")), constant(@q("iran")), "05", 21).
observed(constant(@q("russia")), constant(@q("iran")), "06", 9).
observed(constant(@q("russia")), constant(@q("iran")), "07", 2).
observed(constant(@q("russia")), constant(@q("iran")), "10", 3).
observed(constant(@q("russia")), constant(@q("iran")), "11", 9).
observed(constant(@q("russia")), constant(@q("iran")), "13", 7).
observed(constant(@q("russia")), constant(@q("iran")), "17", 2).
observed(constant(@q("russia")), constant(@q("iran")), "18", 2).
observed(constant(@q("russia")), constant(@q("iran")), "19", 2).
observed(constant(@q("russia")), constant(@q("israel")), "01", 15).
observed(constant(@q("russia")), constant(@q("israel")), "02", 3).
observed(constant(@q("russia")), constant(@q("israel")), "03", 4).
observed(constant(@q("russia")), constant(@q("israel")), "04", 40).
observed(constant(@q("russia")), constant(@q("israel")), "05", 4).
observed(constant(@q("russia")), constant(@q("israel")), "08", 4).
observed(constant(@q("russia")), constant(@q("israel")), "11", 15).
observed(constant(@q("russia")), constant(@q("israel")), "12", 2).
observed(constant(@q("russia")), constant(@q("israel")), "16", 1).
observed(constant(@q("russia")), constant(@q("israel")), "17", 1).
observed(constant(@q("russia")), constant(@q("israel")), "19", 8).
observed(constant(@q("russia")), constant(@q("russia")), "01", 842).
observed(constant(@q("russia")), constant(@q("russia")), "02", 321).
observed(constant(@q("russia")), constant(@q("russia")), "03", 294).
observed(constant(@q("russia")), constant(@q("russia")), "04", 1036).
observed(constant(@q("russia")), constant(@q("russia")), "05", 239).
observed(constant(@q("russia")), constant(@q("russia")), "06", 97).
observed(constant(@q("russia")), constant(@q("russia")), "07", 83).
observed(constant(@q("russia")), constant(@q("russia")), "08", 151).
observed(constant(@q("russia")), constant(@q("russia")), "09", 61).
observed(constant(@q("russia")), constant(@q("russia")), "10", 69).
observed(constant(@q("russia")), constant(@q("russia")), "11", 270).
observed(constant(@q("russia")), constant(@q("russia")), "12", 185).
observed(constant(@q("russia")), constant(@q("russia")), "13", 109).
observed(constant(@q("russia")), constant(@q("russia")), "13f", 62).
observed(constant(@q("russia")), constant(@q("russia")), "14", 19).
observed(constant(@q("russia")), constant(@q("russia")), "15", 56).
observed(constant(@q("russia")), constant(@q("russia")), "16", 56).
observed(constant(@q("russia")), constant(@q("russia")), "17", 245).
observed(constant(@q("russia")), constant(@q("russia")), "18", 103).
observed(constant(@q("russia")), constant(@q("russia")), "19", 608).
observed(constant(@q("russia")), constant(@q("russia")), "20", 2).
observed(constant(@q("russia")), constant(@q("ukraine")), "01", 358).
observed(constant(@q("russia")), constant(@q("ukraine")), "02", 144).
observed(constant(@q("russia")), constant(@q("ukraine")), "03", 268).
observed(constant(@q("russia")), constant(@q("ukraine")), "04", 694).
observed(constant(@q("russia")), constant(@q("ukraine")), "05", 141).
observed(constant(@q("russia")), constant(@q("ukraine")), "06", 39).
observed(constant(@q("russia")), constant(@q("ukraine")), "07", 58).
observed(constant(@q("russia")), constant(@q("ukraine")), "08", 266).
observed(constant(@q("russia")), constant(@q("ukraine")), "09", 7).
observed(constant(@q("russia")), constant(@q("ukraine")), "10", 152).
observed(constant(@q("russia")), constant(@q("ukraine")), "11", 459).
observed(constant(@q("russia")), constant(@q("ukraine")), "12", 179).
observed(constant(@q("russia")), constant(@q("ukraine")), "13", 84).
observed(constant(@q("russia")), constant(@q("ukraine")), "13f", 35).
observed(constant(@q("russia")), constant(@q("ukraine")), "14", 14).
observed(constant(@q("russia")), constant(@q("ukraine")), "15", 27).
observed(constant(@q("russia")), constant(@q("ukraine")), "16", 5).
observed(constant(@q("russia")), constant(@q("ukraine")), "17", 50).
observed(constant(@q("russia")), constant(@q("ukraine")), "18", 90).
observed(constant(@q("russia")), constant(@q("ukraine")), "19", 640).
observed(constant(@q("russia")), constant(@q("united-states")), "01", 145).
observed(constant(@q("russia")), constant(@q("united-states")), "02", 72).
observed(constant(@q("russia")), constant(@q("united-states")), "03", 146).
observed(constant(@q("russia")), constant(@q("united-states")), "04", 560).
observed(constant(@q("russia")), constant(@q("united-states")), "05", 88).
observed(constant(@q("russia")), constant(@q("united-states")), "06", 6).
observed(constant(@q("russia")), constant(@q("united-states")), "07", 8).
observed(constant(@q("russia")), constant(@q("united-states")), "08", 10).
observed(constant(@q("russia")), constant(@q("united-states")), "09", 6).
observed(constant(@q("russia")), constant(@q("united-states")), "10", 17).
observed(constant(@q("russia")), constant(@q("united-states")), "11", 65).
observed(constant(@q("russia")), constant(@q("united-states")), "12", 47).
observed(constant(@q("russia")), constant(@q("united-states")), "13", 7).
observed(constant(@q("russia")), constant(@q("united-states")), "13f", 4).
observed(constant(@q("russia")), constant(@q("united-states")), "14", 12).
observed(constant(@q("russia")), constant(@q("united-states")), "16", 7).
observed(constant(@q("russia")), constant(@q("united-states")), "17", 19).
observed(constant(@q("russia")), constant(@q("united-states")), "18", 2).
observed(constant(@q("russia")), constant(@q("united-states")), "19", 33).
observed(constant(@q("ukraine")), constant(@q("china")), "01", 5).
observed(constant(@q("ukraine")), constant(@q("china")), "02", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "03", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "04", 9).
observed(constant(@q("ukraine")), constant(@q("china")), "05", 2).
observed(constant(@q("ukraine")), constant(@q("china")), "09", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "11", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "13", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "15", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "16", 1).
observed(constant(@q("ukraine")), constant(@q("china")), "19", 1).
observed(constant(@q("ukraine")), constant(@q("iran")), "01", 3).
observed(constant(@q("ukraine")), constant(@q("iran")), "03", 4).
observed(constant(@q("ukraine")), constant(@q("iran")), "04", 11).
observed(constant(@q("ukraine")), constant(@q("iran")), "11", 4).
observed(constant(@q("ukraine")), constant(@q("iran")), "13", 2).
observed(constant(@q("ukraine")), constant(@q("iran")), "15", 3).
observed(constant(@q("ukraine")), constant(@q("iran")), "19", 10).
observed(constant(@q("ukraine")), constant(@q("israel")), "01", 6).
observed(constant(@q("ukraine")), constant(@q("israel")), "02", 3).
observed(constant(@q("ukraine")), constant(@q("israel")), "03", 18).
observed(constant(@q("ukraine")), constant(@q("israel")), "04", 44).
observed(constant(@q("ukraine")), constant(@q("israel")), "05", 13).
observed(constant(@q("ukraine")), constant(@q("israel")), "11", 8).
observed(constant(@q("ukraine")), constant(@q("israel")), "19", 3).
observed(constant(@q("ukraine")), constant(@q("russia")), "01", 434).
observed(constant(@q("ukraine")), constant(@q("russia")), "02", 235).
observed(constant(@q("ukraine")), constant(@q("russia")), "03", 245).
observed(constant(@q("ukraine")), constant(@q("russia")), "04", 751).
observed(constant(@q("ukraine")), constant(@q("russia")), "05", 152).
observed(constant(@q("ukraine")), constant(@q("russia")), "06", 48).
observed(constant(@q("ukraine")), constant(@q("russia")), "07", 59).
observed(constant(@q("ukraine")), constant(@q("russia")), "08", 138).
observed(constant(@q("ukraine")), constant(@q("russia")), "09", 12).
observed(constant(@q("ukraine")), constant(@q("russia")), "10", 78).
observed(constant(@q("ukraine")), constant(@q("russia")), "11", 344).
observed(constant(@q("ukraine")), constant(@q("russia")), "12", 136).
observed(constant(@q("ukraine")), constant(@q("russia")), "13", 81).
observed(constant(@q("ukraine")), constant(@q("russia")), "13f", 26).
observed(constant(@q("ukraine")), constant(@q("russia")), "14", 3).
observed(constant(@q("ukraine")), constant(@q("russia")), "15", 15).
observed(constant(@q("ukraine")), constant(@q("russia")), "16", 25).
observed(constant(@q("ukraine")), constant(@q("russia")), "17", 41).
observed(constant(@q("ukraine")), constant(@q("russia")), "18", 65).
observed(constant(@q("ukraine")), constant(@q("russia")), "19", 469).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "01", 701).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "02", 369).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "03", 463).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "04", 1150).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "05", 258).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "06", 50).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "07", 113).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "08", 169).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "09", 48).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "10", 31).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "11", 199).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "12", 144).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "13", 42).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "13f", 47).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "14", 11).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "15", 16).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "16", 61).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "17", 49).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "18", 81).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "19", 478).
observed(constant(@q("ukraine")), constant(@q("ukraine")), "20", 3).
observed(constant(@q("ukraine")), constant(@q("united-states")), "01", 213).
observed(constant(@q("ukraine")), constant(@q("united-states")), "02", 128).
observed(constant(@q("ukraine")), constant(@q("united-states")), "03", 399).
observed(constant(@q("ukraine")), constant(@q("united-states")), "04", 959).
observed(constant(@q("ukraine")), constant(@q("united-states")), "05", 133).
observed(constant(@q("ukraine")), constant(@q("united-states")), "06", 19).
observed(constant(@q("ukraine")), constant(@q("united-states")), "07", 15).
observed(constant(@q("ukraine")), constant(@q("united-states")), "08", 35).
observed(constant(@q("ukraine")), constant(@q("united-states")), "10", 6).
observed(constant(@q("ukraine")), constant(@q("united-states")), "11", 42).
observed(constant(@q("ukraine")), constant(@q("united-states")), "12", 21).
observed(constant(@q("ukraine")), constant(@q("united-states")), "13", 9).
observed(constant(@q("ukraine")), constant(@q("united-states")), "13f", 2).
observed(constant(@q("ukraine")), constant(@q("united-states")), "14", 4).
observed(constant(@q("ukraine")), constant(@q("united-states")), "15", 11).
observed(constant(@q("ukraine")), constant(@q("united-states")), "16", 4).
observed(constant(@q("ukraine")), constant(@q("united-states")), "17", 3).
observed(constant(@q("ukraine")), constant(@q("united-states")), "18", 2).
observed(constant(@q("ukraine")), constant(@q("united-states")), "19", 38).
observed(constant(@q("united-states")), constant(@q("china")), "01", 98).
observed(constant(@q("united-states")), constant(@q("china")), "02", 28).
observed(constant(@q("united-states")), constant(@q("china")), "03", 36).
observed(constant(@q("united-states")), constant(@q("china")), "04", 153).
observed(constant(@q("united-states")), constant(@q("china")), "05", 43).
observed(constant(@q("united-states")), constant(@q("china")), "06", 74).
observed(constant(@q("united-states")), constant(@q("china")), "07", 21).
observed(constant(@q("united-states")), constant(@q("china")), "08", 37).
observed(constant(@q("united-states")), constant(@q("china")), "09", 9).
observed(constant(@q("united-states")), constant(@q("china")), "10", 11).
observed(constant(@q("united-states")), constant(@q("china")), "11", 48).
observed(constant(@q("united-states")), constant(@q("china")), "12", 17).
observed(constant(@q("united-states")), constant(@q("china")), "13", 18).
observed(constant(@q("united-states")), constant(@q("china")), "13f", 1).
observed(constant(@q("united-states")), constant(@q("china")), "14", 3).
observed(constant(@q("united-states")), constant(@q("china")), "16", 10).
observed(constant(@q("united-states")), constant(@q("china")), "17", 10).
observed(constant(@q("united-states")), constant(@q("china")), "18", 2).
observed(constant(@q("united-states")), constant(@q("china")), "19", 21).
observed(constant(@q("united-states")), constant(@q("iran")), "01", 39).
observed(constant(@q("united-states")), constant(@q("iran")), "02", 18).
observed(constant(@q("united-states")), constant(@q("iran")), "03", 31).
observed(constant(@q("united-states")), constant(@q("iran")), "04", 130).
observed(constant(@q("united-states")), constant(@q("iran")), "05", 58).
observed(constant(@q("united-states")), constant(@q("iran")), "06", 1).
observed(constant(@q("united-states")), constant(@q("iran")), "07", 3).
observed(constant(@q("united-states")), constant(@q("iran")), "08", 8).
observed(constant(@q("united-states")), constant(@q("iran")), "09", 4).
observed(constant(@q("united-states")), constant(@q("iran")), "10", 4).
observed(constant(@q("united-states")), constant(@q("iran")), "11", 19).
observed(constant(@q("united-states")), constant(@q("iran")), "12", 7).
observed(constant(@q("united-states")), constant(@q("iran")), "13", 36).
observed(constant(@q("united-states")), constant(@q("iran")), "13f", 21).
observed(constant(@q("united-states")), constant(@q("iran")), "15", 2).
observed(constant(@q("united-states")), constant(@q("iran")), "16", 5).
observed(constant(@q("united-states")), constant(@q("iran")), "17", 2).
observed(constant(@q("united-states")), constant(@q("iran")), "18", 4).
observed(constant(@q("united-states")), constant(@q("iran")), "19", 50).
observed(constant(@q("united-states")), constant(@q("israel")), "01", 124).
observed(constant(@q("united-states")), constant(@q("israel")), "02", 59).
observed(constant(@q("united-states")), constant(@q("israel")), "03", 145).
observed(constant(@q("united-states")), constant(@q("israel")), "04", 596).
observed(constant(@q("united-states")), constant(@q("israel")), "05", 197).
observed(constant(@q("united-states")), constant(@q("israel")), "06", 15).
observed(constant(@q("united-states")), constant(@q("israel")), "07", 30).
observed(constant(@q("united-states")), constant(@q("israel")), "08", 32).
observed(constant(@q("united-states")), constant(@q("israel")), "09", 8).
observed(constant(@q("united-states")), constant(@q("israel")), "10", 17).
observed(constant(@q("united-states")), constant(@q("israel")), "11", 102).
observed(constant(@q("united-states")), constant(@q("israel")), "12", 31).
observed(constant(@q("united-states")), constant(@q("israel")), "13", 21).
observed(constant(@q("united-states")), constant(@q("israel")), "13f", 5).
observed(constant(@q("united-states")), constant(@q("israel")), "14", 5).
observed(constant(@q("united-states")), constant(@q("israel")), "15", 2).
observed(constant(@q("united-states")), constant(@q("israel")), "16", 10).
observed(constant(@q("united-states")), constant(@q("israel")), "17", 14).
observed(constant(@q("united-states")), constant(@q("israel")), "18", 7).
observed(constant(@q("united-states")), constant(@q("israel")), "19", 38).
observed(constant(@q("united-states")), constant(@q("russia")), "01", 119).
observed(constant(@q("united-states")), constant(@q("russia")), "02", 102).
observed(constant(@q("united-states")), constant(@q("russia")), "03", 141).
observed(constant(@q("united-states")), constant(@q("russia")), "04", 544).
observed(constant(@q("united-states")), constant(@q("russia")), "05", 105).
observed(constant(@q("united-states")), constant(@q("russia")), "06", 10).
observed(constant(@q("united-states")), constant(@q("russia")), "07", 14).
observed(constant(@q("united-states")), constant(@q("russia")), "08", 21).
observed(constant(@q("united-states")), constant(@q("russia")), "09", 5).
observed(constant(@q("united-states")), constant(@q("russia")), "10", 41).
observed(constant(@q("united-states")), constant(@q("russia")), "11", 66).
observed(constant(@q("united-states")), constant(@q("russia")), "12", 23).
observed(constant(@q("united-states")), constant(@q("russia")), "13", 13).
observed(constant(@q("united-states")), constant(@q("russia")), "14", 4).
observed(constant(@q("united-states")), constant(@q("russia")), "15", 2).
observed(constant(@q("united-states")), constant(@q("russia")), "16", 20).
observed(constant(@q("united-states")), constant(@q("russia")), "17", 18).
observed(constant(@q("united-states")), constant(@q("russia")), "18", 9).
observed(constant(@q("united-states")), constant(@q("russia")), "19", 37).
observed(constant(@q("united-states")), constant(@q("ukraine")), "01", 207).
observed(constant(@q("united-states")), constant(@q("ukraine")), "02", 214).
observed(constant(@q("united-states")), constant(@q("ukraine")), "03", 319).
observed(constant(@q("united-states")), constant(@q("ukraine")), "04", 876).
observed(constant(@q("united-states")), constant(@q("ukraine")), "05", 188).
observed(constant(@q("united-states")), constant(@q("ukraine")), "06", 15).
observed(constant(@q("united-states")), constant(@q("ukraine")), "07", 51).
observed(constant(@q("united-states")), constant(@q("ukraine")), "08", 61).
observed(constant(@q("united-states")), constant(@q("ukraine")), "09", 3).
observed(constant(@q("united-states")), constant(@q("ukraine")), "10", 29).
observed(constant(@q("united-states")), constant(@q("ukraine")), "11", 67).
observed(constant(@q("united-states")), constant(@q("ukraine")), "12", 48).
observed(constant(@q("united-states")), constant(@q("ukraine")), "13", 14).
observed(constant(@q("united-states")), constant(@q("ukraine")), "15", 31).
observed(constant(@q("united-states")), constant(@q("ukraine")), "16", 7).
observed(constant(@q("united-states")), constant(@q("ukraine")), "17", 8).
observed(constant(@q("united-states")), constant(@q("ukraine")), "18", 4).
observed(constant(@q("united-states")), constant(@q("ukraine")), "19", 24).
observed(constant(@q("united-states")), constant(@q("united-states")), "01", 10855).
observed(constant(@q("united-states")), constant(@q("united-states")), "02", 4996).
observed(constant(@q("united-states")), constant(@q("united-states")), "03", 3369).
observed(constant(@q("united-states")), constant(@q("united-states")), "04", 12158).
observed(constant(@q("united-states")), constant(@q("united-states")), "05", 5091).
observed(constant(@q("united-states")), constant(@q("united-states")), "06", 1515).
observed(constant(@q("united-states")), constant(@q("united-states")), "07", 3477).
observed(constant(@q("united-states")), constant(@q("united-states")), "08", 2701).
observed(constant(@q("united-states")), constant(@q("united-states")), "09", 1901).
observed(constant(@q("united-states")), constant(@q("united-states")), "10", 671).
observed(constant(@q("united-states")), constant(@q("united-states")), "11", 3902).
observed(constant(@q("united-states")), constant(@q("united-states")), "12", 2170).
observed(constant(@q("united-states")), constant(@q("united-states")), "13", 829).
observed(constant(@q("united-states")), constant(@q("united-states")), "13f", 156).
observed(constant(@q("united-states")), constant(@q("united-states")), "14", 275).
observed(constant(@q("united-states")), constant(@q("united-states")), "15", 180).
observed(constant(@q("united-states")), constant(@q("united-states")), "16", 512).
observed(constant(@q("united-states")), constant(@q("united-states")), "17", 3979).
observed(constant(@q("united-states")), constant(@q("united-states")), "18", 1315).
observed(constant(@q("united-states")), constant(@q("united-states")), "19", 5139).
observed(constant(@q("united-states")), constant(@q("united-states")), "20", 10).
rootRate("01", 1).
rootRate("02", 2).
rootRate("03", 3).
rootRate("04", 1).
rootRate("05", 2).
rootRate("06", 4).
rootRate("07", 3).
rootRate("08", 3).
rootRate("09", 4).
rootRate("10", 5).
rootRate("11", 3).
rootRate("12", 4).
rootRate("13f", 7).
rootRate("14", 6).
rootRate("15", 6).
rootRate("16", 5).
rootRate("17", 3).
rootRate("18", 4).
rootRate("19", 3).
rootRate("20", 8).
rootRateOn("01", constant(@q("china")), constant(@q("iran")), 2).
rootRateOn("01", constant(@q("iran")), constant(@q("china")), 2).
rootRateOn("02", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("02", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("03", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("03", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("04", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("04", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("05", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("05", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("06", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("06", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("07", constant(@q("china")), constant(@q("iran")), 3).
rootRateOn("07", constant(@q("iran")), constant(@q("china")), 3).
rootRateOn("08", constant(@q("china")), constant(@q("iran")), 3).
rootRateOn("08", constant(@q("iran")), constant(@q("china")), 3).
rootRateOn("09", constant(@q("china")), constant(@q("iran")), 3).
rootRateOn("09", constant(@q("iran")), constant(@q("china")), 3).
rootRateOn("10", constant(@q("china")), constant(@q("iran")), 4).
rootRateOn("10", constant(@q("iran")), constant(@q("china")), 4).
rootRateOn("11", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("11", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("12", constant(@q("china")), constant(@q("iran")), 2).
rootRateOn("12", constant(@q("iran")), constant(@q("china")), 2).
rootRateOn("13", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("13", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("13f", constant(@q("china")), constant(@q("iran")), 3).
rootRateOn("13f", constant(@q("iran")), constant(@q("china")), 3).
rootRateOn("15", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("15", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("16", constant(@q("china")), constant(@q("iran")), 1).
rootRateOn("16", constant(@q("iran")), constant(@q("china")), 1).
rootRateOn("17", constant(@q("china")), constant(@q("iran")), 3).
rootRateOn("17", constant(@q("iran")), constant(@q("china")), 3).
rootRateOn("18", constant(@q("china")), constant(@q("iran")), 4).
rootRateOn("18", constant(@q("iran")), constant(@q("china")), 4).
rootRateOn("19", constant(@q("china")), constant(@q("iran")), 4).
rootRateOn("19", constant(@q("iran")), constant(@q("china")), 4).
rootRateOn("01", constant(@q("china")), constant(@q("israel")), 2).
rootRateOn("01", constant(@q("israel")), constant(@q("china")), 2).
rootRateOn("02", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("02", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("03", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("03", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("04", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("04", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("05", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("05", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("06", constant(@q("china")), constant(@q("israel")), 2).
rootRateOn("06", constant(@q("israel")), constant(@q("china")), 2).
rootRateOn("07", constant(@q("china")), constant(@q("israel")), 2).
rootRateOn("07", constant(@q("israel")), constant(@q("china")), 2).
rootRateOn("08", constant(@q("china")), constant(@q("israel")), 3).
rootRateOn("08", constant(@q("israel")), constant(@q("china")), 3).
rootRateOn("09", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("09", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("10", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("10", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("11", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("11", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("12", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("12", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("13", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("13", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("14", constant(@q("china")), constant(@q("israel")), 3).
rootRateOn("14", constant(@q("israel")), constant(@q("china")), 3).
rootRateOn("15", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("15", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("16", constant(@q("china")), constant(@q("israel")), 1).
rootRateOn("16", constant(@q("israel")), constant(@q("china")), 1).
rootRateOn("17", constant(@q("china")), constant(@q("israel")), 3).
rootRateOn("17", constant(@q("israel")), constant(@q("china")), 3).
rootRateOn("18", constant(@q("china")), constant(@q("israel")), 2).
rootRateOn("18", constant(@q("israel")), constant(@q("china")), 2).
rootRateOn("19", constant(@q("china")), constant(@q("israel")), 3).
rootRateOn("19", constant(@q("israel")), constant(@q("china")), 3).
rootRateOn("01", constant(@q("china")), constant(@q("russia")), 2).
rootRateOn("01", constant(@q("russia")), constant(@q("china")), 2).
rootRateOn("02", constant(@q("china")), constant(@q("russia")), 2).
rootRateOn("02", constant(@q("russia")), constant(@q("china")), 2).
rootRateOn("03", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("03", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("04", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("04", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("05", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("05", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("06", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("06", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("07", constant(@q("china")), constant(@q("russia")), 2).
rootRateOn("07", constant(@q("russia")), constant(@q("china")), 2).
rootRateOn("08", constant(@q("china")), constant(@q("russia")), 2).
rootRateOn("08", constant(@q("russia")), constant(@q("china")), 2).
rootRateOn("09", constant(@q("china")), constant(@q("russia")), 3).
rootRateOn("09", constant(@q("russia")), constant(@q("china")), 3).
rootRateOn("10", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("10", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("11", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("11", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("12", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("12", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("13", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("13", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("13f", constant(@q("china")), constant(@q("russia")), 2).
rootRateOn("13f", constant(@q("russia")), constant(@q("china")), 2).
rootRateOn("14", constant(@q("china")), constant(@q("russia")), 3).
rootRateOn("14", constant(@q("russia")), constant(@q("china")), 3).
rootRateOn("15", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("15", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("16", constant(@q("china")), constant(@q("russia")), 1).
rootRateOn("16", constant(@q("russia")), constant(@q("china")), 1).
rootRateOn("17", constant(@q("china")), constant(@q("russia")), 3).
rootRateOn("17", constant(@q("russia")), constant(@q("china")), 3).
rootRateOn("18", constant(@q("china")), constant(@q("russia")), 5).
rootRateOn("18", constant(@q("russia")), constant(@q("china")), 5).
rootRateOn("19", constant(@q("china")), constant(@q("russia")), 3).
rootRateOn("19", constant(@q("russia")), constant(@q("china")), 3).
rootRateOn("01", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("01", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("02", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("02", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("03", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("03", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("04", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("04", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("05", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("05", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("06", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("06", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("07", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("07", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("08", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("08", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("09", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("09", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("10", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("10", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("11", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("11", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("12", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("12", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("13", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("13", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("13f", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("13f", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("14", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("14", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("15", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("15", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("16", constant(@q("china")), constant(@q("ukraine")), 1).
rootRateOn("16", constant(@q("ukraine")), constant(@q("china")), 1).
rootRateOn("17", constant(@q("china")), constant(@q("ukraine")), 3).
rootRateOn("17", constant(@q("ukraine")), constant(@q("china")), 3).
rootRateOn("19", constant(@q("china")), constant(@q("ukraine")), 2).
rootRateOn("19", constant(@q("ukraine")), constant(@q("china")), 2).
rootRateOn("01", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("01", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("02", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("02", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("03", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("03", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("04", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("04", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("05", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("05", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("06", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("06", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("07", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("07", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("08", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("08", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("09", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("09", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("10", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("10", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("11", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("11", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("12", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("12", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("13", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("13", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("13f", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("13f", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("14", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("14", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("15", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("15", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("16", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("16", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("17", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("17", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("18", constant(@q("china")), constant(@q("united-states")), 3).
rootRateOn("18", constant(@q("united-states")), constant(@q("china")), 3).
rootRateOn("19", constant(@q("china")), constant(@q("united-states")), 2).
rootRateOn("19", constant(@q("united-states")), constant(@q("china")), 2).
rootRateOn("20", constant(@q("china")), constant(@q("united-states")), 1).
rootRateOn("20", constant(@q("united-states")), constant(@q("china")), 1).
rootRateOn("01", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("01", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("02", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("02", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("03", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("03", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("04", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("04", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("05", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("05", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("06", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("06", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("07", constant(@q("iran")), constant(@q("israel")), 3).
rootRateOn("07", constant(@q("israel")), constant(@q("iran")), 3).
rootRateOn("08", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("08", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("09", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("09", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("10", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("10", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("11", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("11", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("12", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("12", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("13", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("13", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("13f", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("13f", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("14", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("14", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("15", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("15", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("16", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("16", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("17", constant(@q("iran")), constant(@q("israel")), 2).
rootRateOn("17", constant(@q("israel")), constant(@q("iran")), 2).
rootRateOn("18", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("18", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("19", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("19", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("20", constant(@q("iran")), constant(@q("israel")), 1).
rootRateOn("20", constant(@q("israel")), constant(@q("iran")), 1).
rootRateOn("01", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("01", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("02", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("02", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("03", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("03", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("04", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("04", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("05", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("05", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("06", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("06", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("07", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("07", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("08", constant(@q("iran")), constant(@q("russia")), 3).
rootRateOn("08", constant(@q("russia")), constant(@q("iran")), 3).
rootRateOn("09", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("09", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("10", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("10", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("11", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("11", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("12", constant(@q("iran")), constant(@q("russia")), 3).
rootRateOn("12", constant(@q("russia")), constant(@q("iran")), 3).
rootRateOn("13", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("13", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("13f", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("13f", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("14", constant(@q("iran")), constant(@q("russia")), 4).
rootRateOn("14", constant(@q("russia")), constant(@q("iran")), 4).
rootRateOn("15", constant(@q("iran")), constant(@q("russia")), 3).
rootRateOn("15", constant(@q("russia")), constant(@q("iran")), 3).
rootRateOn("16", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("16", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("17", constant(@q("iran")), constant(@q("russia")), 3).
rootRateOn("17", constant(@q("russia")), constant(@q("iran")), 3).
rootRateOn("18", constant(@q("iran")), constant(@q("russia")), 1).
rootRateOn("18", constant(@q("russia")), constant(@q("iran")), 1).
rootRateOn("19", constant(@q("iran")), constant(@q("russia")), 2).
rootRateOn("19", constant(@q("russia")), constant(@q("iran")), 2).
rootRateOn("01", constant(@q("iran")), constant(@q("ukraine")), 3).
rootRateOn("01", constant(@q("ukraine")), constant(@q("iran")), 3).
rootRateOn("02", constant(@q("iran")), constant(@q("ukraine")), 3).
rootRateOn("02", constant(@q("ukraine")), constant(@q("iran")), 3).
rootRateOn("03", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("03", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("04", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("04", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("05", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("05", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("10", constant(@q("iran")), constant(@q("ukraine")), 2).
rootRateOn("10", constant(@q("ukraine")), constant(@q("iran")), 2).
rootRateOn("11", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("11", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("13", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("13", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("15", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("15", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("16", constant(@q("iran")), constant(@q("ukraine")), 2).
rootRateOn("16", constant(@q("ukraine")), constant(@q("iran")), 2).
rootRateOn("17", constant(@q("iran")), constant(@q("ukraine")), 2).
rootRateOn("17", constant(@q("ukraine")), constant(@q("iran")), 2).
rootRateOn("18", constant(@q("iran")), constant(@q("ukraine")), 3).
rootRateOn("18", constant(@q("ukraine")), constant(@q("iran")), 3).
rootRateOn("19", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("19", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("20", constant(@q("iran")), constant(@q("ukraine")), 1).
rootRateOn("20", constant(@q("ukraine")), constant(@q("iran")), 1).
rootRateOn("01", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("01", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("02", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("02", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("03", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("03", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("04", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("04", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("05", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("05", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("06", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("06", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("07", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("07", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("08", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("08", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("09", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("09", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("10", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("10", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("11", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("11", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("12", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("12", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("13", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("13", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("13f", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("13f", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("14", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("14", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("15", constant(@q("iran")), constant(@q("united-states")), 3).
rootRateOn("15", constant(@q("united-states")), constant(@q("iran")), 3).
rootRateOn("16", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("16", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("17", constant(@q("iran")), constant(@q("united-states")), 2).
rootRateOn("17", constant(@q("united-states")), constant(@q("iran")), 2).
rootRateOn("18", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("18", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("19", constant(@q("iran")), constant(@q("united-states")), 1).
rootRateOn("19", constant(@q("united-states")), constant(@q("iran")), 1).
rootRateOn("01", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("01", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("02", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("02", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("03", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("03", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("04", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("04", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("05", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("05", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("06", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("06", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("07", constant(@q("israel")), constant(@q("russia")), 3).
rootRateOn("07", constant(@q("russia")), constant(@q("israel")), 3).
rootRateOn("08", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("08", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("09", constant(@q("israel")), constant(@q("russia")), 3).
rootRateOn("09", constant(@q("russia")), constant(@q("israel")), 3).
rootRateOn("10", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("10", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("11", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("11", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("12", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("12", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("13", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("13", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("13f", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("13f", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("14", constant(@q("israel")), constant(@q("russia")), 3).
rootRateOn("14", constant(@q("russia")), constant(@q("israel")), 3).
rootRateOn("16", constant(@q("israel")), constant(@q("russia")), 1).
rootRateOn("16", constant(@q("russia")), constant(@q("israel")), 1).
rootRateOn("17", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("17", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("18", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("18", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("19", constant(@q("israel")), constant(@q("russia")), 2).
rootRateOn("19", constant(@q("russia")), constant(@q("israel")), 2).
rootRateOn("01", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("01", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("02", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("02", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("03", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("03", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("04", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("04", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("05", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("05", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("06", constant(@q("israel")), constant(@q("ukraine")), 3).
rootRateOn("06", constant(@q("ukraine")), constant(@q("israel")), 3).
rootRateOn("07", constant(@q("israel")), constant(@q("ukraine")), 2).
rootRateOn("07", constant(@q("ukraine")), constant(@q("israel")), 2).
rootRateOn("08", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("08", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("09", constant(@q("israel")), constant(@q("ukraine")), 4).
rootRateOn("09", constant(@q("ukraine")), constant(@q("israel")), 4).
rootRateOn("10", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("10", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("11", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("11", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("12", constant(@q("israel")), constant(@q("ukraine")), 2).
rootRateOn("12", constant(@q("ukraine")), constant(@q("israel")), 2).
rootRateOn("13", constant(@q("israel")), constant(@q("ukraine")), 4).
rootRateOn("13", constant(@q("ukraine")), constant(@q("israel")), 4).
rootRateOn("13f", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("13f", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("14", constant(@q("israel")), constant(@q("ukraine")), 2).
rootRateOn("14", constant(@q("ukraine")), constant(@q("israel")), 2).
rootRateOn("16", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("16", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("17", constant(@q("israel")), constant(@q("ukraine")), 4).
rootRateOn("17", constant(@q("ukraine")), constant(@q("israel")), 4).
rootRateOn("18", constant(@q("israel")), constant(@q("ukraine")), 3).
rootRateOn("18", constant(@q("ukraine")), constant(@q("israel")), 3).
rootRateOn("19", constant(@q("israel")), constant(@q("ukraine")), 2).
rootRateOn("19", constant(@q("ukraine")), constant(@q("israel")), 2).
rootRateOn("20", constant(@q("israel")), constant(@q("ukraine")), 1).
rootRateOn("20", constant(@q("ukraine")), constant(@q("israel")), 1).
rootRateOn("01", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("01", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("02", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("02", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("03", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("03", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("04", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("04", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("05", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("05", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("06", constant(@q("israel")), constant(@q("united-states")), 2).
rootRateOn("06", constant(@q("united-states")), constant(@q("israel")), 2).
rootRateOn("07", constant(@q("israel")), constant(@q("united-states")), 2).
rootRateOn("07", constant(@q("united-states")), constant(@q("israel")), 2).
rootRateOn("08", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("08", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("09", constant(@q("israel")), constant(@q("united-states")), 2).
rootRateOn("09", constant(@q("united-states")), constant(@q("israel")), 2).
rootRateOn("10", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("10", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("11", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("11", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("12", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("12", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("13", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("13", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("13f", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("13f", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("14", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("14", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("15", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("15", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("16", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("16", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("17", constant(@q("israel")), constant(@q("united-states")), 2).
rootRateOn("17", constant(@q("united-states")), constant(@q("israel")), 2).
rootRateOn("18", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("18", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("19", constant(@q("israel")), constant(@q("united-states")), 2).
rootRateOn("19", constant(@q("united-states")), constant(@q("israel")), 2).
rootRateOn("20", constant(@q("israel")), constant(@q("united-states")), 1).
rootRateOn("20", constant(@q("united-states")), constant(@q("israel")), 1).
rootRateOn("01", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("01", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("02", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("02", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("03", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("03", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("04", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("04", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("05", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("05", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("06", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("06", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("07", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("07", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("08", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("08", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("09", constant(@q("russia")), constant(@q("ukraine")), 3).
rootRateOn("09", constant(@q("ukraine")), constant(@q("russia")), 3).
rootRateOn("10", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("10", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("11", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("11", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("12", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("12", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("13", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("13", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("13f", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("13f", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("14", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("14", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("15", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("15", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("16", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("16", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("17", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("17", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("18", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("18", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("19", constant(@q("russia")), constant(@q("ukraine")), 1).
rootRateOn("19", constant(@q("ukraine")), constant(@q("russia")), 1).
rootRateOn("20", constant(@q("russia")), constant(@q("ukraine")), 2).
rootRateOn("20", constant(@q("ukraine")), constant(@q("russia")), 2).
rootRateOn("01", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("01", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("02", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("02", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("03", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("03", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("04", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("04", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("05", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("05", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("06", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("06", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("07", constant(@q("russia")), constant(@q("united-states")), 3).
rootRateOn("07", constant(@q("united-states")), constant(@q("russia")), 3).
rootRateOn("08", constant(@q("russia")), constant(@q("united-states")), 2).
rootRateOn("08", constant(@q("united-states")), constant(@q("russia")), 2).
rootRateOn("09", constant(@q("russia")), constant(@q("united-states")), 2).
rootRateOn("09", constant(@q("united-states")), constant(@q("russia")), 2).
rootRateOn("10", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("10", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("11", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("11", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("12", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("12", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("13", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("13", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("13f", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("13f", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("14", constant(@q("russia")), constant(@q("united-states")), 3).
rootRateOn("14", constant(@q("united-states")), constant(@q("russia")), 3).
rootRateOn("15", constant(@q("russia")), constant(@q("united-states")), 2).
rootRateOn("15", constant(@q("united-states")), constant(@q("russia")), 2).
rootRateOn("16", constant(@q("russia")), constant(@q("united-states")), 1).
rootRateOn("16", constant(@q("united-states")), constant(@q("russia")), 1).
rootRateOn("17", constant(@q("russia")), constant(@q("united-states")), 2).
rootRateOn("17", constant(@q("united-states")), constant(@q("russia")), 2).
rootRateOn("18", constant(@q("russia")), constant(@q("united-states")), 3).
rootRateOn("18", constant(@q("united-states")), constant(@q("russia")), 3).
rootRateOn("19", constant(@q("russia")), constant(@q("united-states")), 2).
rootRateOn("19", constant(@q("united-states")), constant(@q("russia")), 2).
rootRateOn("20", constant(@q("russia")), constant(@q("united-states")), 4).
rootRateOn("20", constant(@q("united-states")), constant(@q("russia")), 4).
rootRateOn("01", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("01", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("02", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("02", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("03", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("03", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("04", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("04", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("05", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("05", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("06", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("06", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("07", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("07", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("08", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("08", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("09", constant(@q("ukraine")), constant(@q("united-states")), 4).
rootRateOn("09", constant(@q("united-states")), constant(@q("ukraine")), 4).
rootRateOn("10", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("10", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("11", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("11", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("12", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("12", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("13", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("13", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("13f", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("13f", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("14", constant(@q("ukraine")), constant(@q("united-states")), 4).
rootRateOn("14", constant(@q("united-states")), constant(@q("ukraine")), 4).
rootRateOn("15", constant(@q("ukraine")), constant(@q("united-states")), 2).
rootRateOn("15", constant(@q("united-states")), constant(@q("ukraine")), 2).
rootRateOn("16", constant(@q("ukraine")), constant(@q("united-states")), 1).
rootRateOn("16", constant(@q("united-states")), constant(@q("ukraine")), 1).
rootRateOn("17", constant(@q("ukraine")), constant(@q("united-states")), 4).
rootRateOn("17", constant(@q("united-states")), constant(@q("ukraine")), 4).
rootRateOn("18", constant(@q("ukraine")), constant(@q("united-states")), 3).
rootRateOn("18", constant(@q("united-states")), constant(@q("ukraine")), 3).
rootRateOn("19", constant(@q("ukraine")), constant(@q("united-states")), 3).
rootRateOn("19", constant(@q("united-states")), constant(@q("ukraine")), 3).
driftRate(5, 180).
motive(constant(@q("china")), variable((@q("partners"), constant(@q("china")), constant(@q("russia")))), 10).
motive(constant(@q("china")), variable((@q("partners"), constant(@q("china")), constant(@q("united-states")))), 10).
motive(constant(@q("iran")), variable((@q("partners"), constant(@q("iran")), constant(@q("russia")))), 10).
motive(constant(@q("iran")), variable((@q("sanctions"), constant(@q("united-states")), constant(@q("iran")))), -15).
motive(constant(@q("russia")), variable((@q("allied"), constant(@q("ukraine")), constant(@q("united-states")))), -20).
motive(constant(@q("russia")), variable((@q("partners"), constant(@q("russia")), constant(@q("united-states")))), 10).
motive(constant(@q("russia")), variable((@q("sanctions"), constant(@q("ukraine")), constant(@q("russia")))), -15).
motive(constant(@q("russia")), variable((@q("sanctions"), constant(@q("united-states")), constant(@q("russia")))), -15).
motive(constant(@q("ukraine")), variable((@q("partners"), constant(@q("ukraine")), constant(@q("united-states")))), 10).
motive(constant(@q("ukraine")), variable((@q("sanctions"), constant(@q("russia")), constant(@q("ukraine")))), -15).
motive(constant(@q("united-states")), variable((@q("partners"), constant(@q("china")), constant(@q("united-states")))), 10).
motive(constant(@q("united-states")), variable((@q("partners"), constant(@q("russia")), constant(@q("united-states")))), 10).
motive(constant(@q("united-states")), variable((@q("partners"), constant(@q("ukraine")), constant(@q("united-states")))), 10).
motive(constant(@q("united-states")), variable((@q("reformed"), constant(@q("iran")))), 10).

%% ------- base encoding (exactly-one rule filtered out) -------
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Sequential horizon encoding -- CORE layer.
%
%   owns:     type/1 constant/1 has/2 variable/1 boolean/1 action/1
%             precondition/3 postcondition/4 initialState/2 goal/2
%   requires: --
%
% Core is loaded by every profile and is always loaded first, so the program
% parts and the `query(t)` external below are declared exactly once.
%
% Multi-shot structure (iclingo-style), shared by every layer:
%   base     -- the task facts (added by the planner) and the initial state.
%   step(t)  -- exactly one action at timestep t, its effects, and inertia.
%   check(t) -- the goal test at timestep t, gated on the external query(t)
%               so a deepening search can retire the test of horizon t and
%               move on to t+1 without regrounding earlier steps.
%
% The planner grounds base + check(0), then incrementally step(t) + check(t)
% for t = 1, 2, ... releasing query(t-1) each time. A fixed-horizon solve
% grounds base, step(1..h), check(h) in one go and sets query(h).
%
% Timesteps double as SMTPlan-style *happenings* when the task has durative
% actions; see the temporal layer.
%
% Every layer contributes rules to these same three parts: clingo merges
% `#program` parts of the same name across the files handed to it, so the
% composed program is exactly the concatenation of the loaded layers. Layer
% files reference each other's predicates only through `#defined`, which is
% what makes an unloaded layer inert rather than an error.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Every layer file opens by pinning the current program part, so that loading the
% layers as separate files and concatenating them into one program (what
% PLASPPlanner.lp_program does) are the same program. Without it the statements
% above a file's first `#program` would inherit the part the previous file
% happened to end in.
#program base.
% Predicates that may legitimately be absent from a task's facts.
% occurs/2 is absent until the first step(t) part is grounded (horizon 0).
#defined occurs/2.
#defined action/1.
#defined goal/2.
#defined precondition/3.
#defined postcondition/4.
% The conditional-effect rule below reads the disjunctive layer's vocabulary so
% that an effect condition may carry a disjunction. This is the one place core
% points *up* at a layer, and it stays inert without it: a conditional literal
% whose condition (`orGroup(Effect, G)`) has no instances is vacuously true.
#defined orGroup/2.
#defined orGroupHolds/3.
#show occurs/2.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Establish initial state
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program base.
holds(Variable,Value,0) :- initialState(Variable,Value).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Perform actions
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program step(t).
% Check preconditions
:- occurs(Action,t); precondition(Action,Variable,Value); not holds(Variable,Value,(t-1)).
% Apply effects. A conditional effect fires when every precondition/3 atom of its
% Effect term holds at t-1 and every disjunctive condition it carries does too --
% the orGroup/2 vocabulary of the disjunctive layer, keyed by the effect term
% instead of an action (the constraint on orGroup/2 there is guarded by occurs/2,
% so an effect's groups are only ever read here).
caused(Variable,Value,t) :- occurs(Action,t); postcondition(Action,Effect,Variable,Value); holds(VariablePre,ValuePre,(t-1)): precondition(Effect,VariablePre,ValuePre); orGroupHolds(Effect,G,t): orGroup(Effect,G).
% Inertia
modified(Variable,t) :- caused(Variable,Value,t).
% An action may set and clear the same fluent at one step -- two conditional
% effects whose conditions both hold, say, which is the shape the ADL domains
% reach through `forall`/`when` over the same predicate. PDDL settles it the
% same way STRIPS does: the add wins. Arbitrating it here rather than dropping
% one of the effects up front is what keeps a *conditional* clear alive for the
% states its condition picks out; without it both values would hold at once,
% which is not a state at all. A non-boolean value has no such rule -- two
% effects assigning one numeric fluent different values is a malformed task,
% not a race with a winner.
holds(Variable,Value,t) :- caused(Variable,Value,t); Value != value(Variable,false).
holds(Variable,value(Variable,false),t) :- caused(Variable,value(Variable,false),t); not caused(Variable,value(Variable,true),t).
holds(variable(V),Value,t) :- holds(variable(V),Value,(t-1)); not modified(variable(V),t).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Verify that goal is met
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program check(t).
#external query(t). [false]
:- query(t); goal(Variable,Value); not holds(Variable,Value,t).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Sequential horizon encoding -- NUMERIC layer.
%
%   owns:     numVariable/1 numConst/2 numTerm/3 numPrecondition/4 numEffect/3
%             numAssign/3 numEffectExpr/3 numAssignExpr/3 numGoal/3
%             numCondEffect/4 numCondEffectExpr/4 numCondAssignExpr/4
%   requires: core (holds/3, occurs/2, the caused/modified inertia)
%             disjunctive, but only where a conditional numeric effect carries a
%             disjunctive (or numeric) condition -- read through `#defined`
%             orGroup/orGroupHolds, so the rules are inert without it
%
% Numeric fluents ride on core's holds/3 chain -- a numeric variable's value is
% carried as `holds(V, value(V, X), t)`, so core's inertia rule propagates it and
% this layer adds no frame axiom of its own. numval/3 projects that atom to its
% integer and numValue/3 evaluates linear expressions over it.
%
% numval/3 (and the numTerm/numConst side facts) is the interface other layers
% read: the disjunctive layer's numeric literals and the temporal layer's
% over-all comparisons state each comparison as a difference #sum over numval,
% exactly as the precondition and goal comparisons below do, and are inert
% without this layer because no numConst/numTerm facts exist to fire them.
% numValue/3 -- the expression's value REIFIED into an atom -- survives only
% where the value must become part of a derived term: the expression effects
% (numEffectExpr/numAssignExpr), which bind it as the delta or the assigned
% value. Everything else deliberately avoids the atom form: an assignment
% aggregate grounds one candidate rule instance per reachable value, each
% carrying its whole element list, and a comparison joining two such atoms
% grounds one instance per VALUE PAIR -- both blow up as reachable ranges
% widen with the horizon, which is the dominant grounding cost on numeric
% tasks. A difference #sum grounds once per guard and step instead.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Every layer file opens by pinning the current program part, so that loading the
% layers as separate files and concatenating them into one program (what
% PLASPPlanner.lp_program does) are the same program. Without it the statements
% above a file's first `#program` would inherit the part the previous file
% happened to end in.
#program base.
#defined numGoal/3.
#defined numVariable/1.
#defined numConst/2.
#defined numTerm/3.
#defined numPrecondition/4.
#defined numEffect/3.
#defined numAssign/3.
#defined numEffectExpr/3.
#defined numAssignExpr/3.
#defined numCondEffect/4.
#defined numCondEffectExpr/4.
#defined numCondAssignExpr/4.
% Read by the conditional-effect rules below, which are how a numeric effect
% gets a condition. `precondition/3` is core's; the orGroup pair is the
% disjunctive layer's, and is also where a *numeric* condition on a conditional
% effect lives -- the encoder states it as a one-disjunct group, so it is judged
% by that layer's difference #sum rather than needing a rule of its own here.
#defined precondition/3.
#defined orGroup/2.
#defined orGroupHolds/3.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Initial state
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program base.
% numval projects a numeric variable's holds atom to its integer.
numval(V,X,0) :- holds(V,value(V,X),0); numVariable(V).
% A side of a numeric comparison is the linear expression `K1*V1 + ... + C`.
% numConst/2 states its constant and declares it (so a constant-only side, whose
% sum is empty, still gets a value); one numTerm/3 states each K*V. Keeping the
% terms in their own facts is what lets a side hold any number of fluents
% without the comparison's arity depending on how many -- `(+ (x ?b) (y ?b))`
% and `(* 2 (x ?f))` are ordinary expressions here, not special cases.
%
% numValue is derived ONLY for the expressions the effect rules read (see the
% header): those must bind the value as a term. Comparisons never go through
% it, so a task without expression effects grounds no numValue at all.
numValueNeeded(E) :- numEffectExpr(_,_,E).
numValueNeeded(E) :- numAssignExpr(_,_,E).
numValueNeeded(E) :- numCondEffectExpr(_,_,_,E).
numValueNeeded(E) :- numCondAssignExpr(_,_,_,E).
numValue(E,(S+C),0) :- numValueNeeded(E); numConst(E,C); S = #sum { (X*K),V: numTerm(E,K,V), numval(V,X,0) }.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Preconditions, effects, and the value of every expression at t
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program step(t).
% Numeric preconditions: linear comparisons of the two sides at t-1, stated as
% ONE #sum over the difference of their term sums against the constants' gap:
% `S1 >= S2` is `T1 + C1 >= T2 + C2` is `T1 - T2 >= C2 - C1`. One ground rule
% per guard and step, elements linear in the sides' fluents -- where a join of
% two reified values grounds one instance per candidate value PAIR. The side
% tags (1/2) keep an element of E1 distinct from the same fluent's element of
% E2, so a fluent shared by both sides is summed once per side, and comparing
% an expression against itself sums to zero as it should. The positive
% numConst atoms keep the original vacuousness: a comparison whose side was
% never declared constrains nothing.
:- occurs(A,t); numPrecondition(A,lt,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) <= #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
:- occurs(A,t); numPrecondition(A,le,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) < #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
:- occurs(A,t); numPrecondition(A,eq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) != #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
:- occurs(A,t); numPrecondition(A,neq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) = #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
% Numeric effects: constant-delta updates and constant assignments. They feed
% core's caused/3, so core's inertia and modified/2 handle them like any effect.
caused(V,value(V,K),t) :- occurs(A,t); numAssign(A,V,K).
% Effects whose delta or assigned value is itself a linear expression over the
% state: the expression is evaluated at t-1 through numValue/3, exactly as a
% precondition's sides are, and applied at t. Kept apart from the constant
% forms so a task without them grounds exactly what it did before.
caused(V,value(V,(X+D)),t) :- occurs(A,t); numEffectExpr(A,V,E); holds(V,value(V,X),(t-1)); numValue(E,D,(t-1)).
caused(V,value(V,D),t) :- occurs(A,t); numAssignExpr(A,V,E); numValue(E,D,(t-1)).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Conditional numeric effects
%
% A conditional *boolean* effect rides on core's caused/3, which states the
% variable's new value outright -- and so does a conditional numeric assignment
% of a constant. The other numeric shapes cannot: a delta's new value is the old
% one plus something, and PDDL's reading of two deltas that both fire is that
% they *add*. Two caused/3 atoms would be two states rather than one sum, so the
% deltas are collected first and applied once.
%
% An effect fires under exactly the conditions core's caused/3 fires one: every
% precondition/3 atom of its effect term holds at the step before, and so does
% every disjunctive group the term carries. A numeric condition is one of those
% groups (a single disjunct holding a single comparison), which is what lets it
% be judged by the disjunctive layer's difference #sum instead of a rule here.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
numCondTerm(A,Eff) :- numCondEffect(A,Eff,_,_).
numCondTerm(A,Eff) :- numCondEffectExpr(A,Eff,_,_).
numCondTerm(A,Eff) :- numCondAssignExpr(A,Eff,_,_).
numEffectFires(A,Eff,t) :- occurs(A,t); numCondTerm(A,Eff); holds(VariablePre,ValuePre,(t-1)): precondition(Eff,VariablePre,ValuePre); orGroupHolds(Eff,G,t): orGroup(Eff,G).
% One element per firing delta, keyed by its effect term so that two effects
% with the same delta both count -- and so that a `forall` conditional effect,
% whose term carries the binding, contributes once per binding.
numDelta(V,Eff,D,t) :- numCondEffect(A,Eff,V,D); numEffectFires(A,Eff,t).
numDelta(V,Eff,D,t) :- numCondEffectExpr(A,Eff,V,E); numEffectFires(A,Eff,t); numValue(E,D,(t-1)).
numDeltaFired(V,t) :- numDelta(V,_,_,t).
caused(V,value(V,(X+S)),t) :- numDeltaFired(V,t); holds(V,value(V,X),(t-1)); S = #sum { D,Eff: numDelta(V,Eff,D,t) }.
% A conditional assignment whose value reads the state, evaluated at t-1 like
% any other expression. The constant case never reaches here: it rides on
% core's postcondition/caused, exactly as a conditional boolean effect does.
caused(V,value(V,D),t) :- numCondAssignExpr(A,Eff,V,E); numEffectFires(A,Eff,t); numValue(E,D,(t-1)).
numval(V,X,t) :- holds(V,value(V,X),t); numVariable(V).
numValue(E,(S+C),t) :- numValueNeeded(E); numConst(E,C); S = #sum { (X*K),V: numTerm(E,K,V), numval(V,X,t) }.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Numeric goals
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program check(t).
% Linear comparisons at the goal step, stated as difference #sums over
% numval(_, _, t) exactly as numeric preconditions are at t-1.
:- query(t); numGoal(lt,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) <= #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
:- query(t); numGoal(le,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) < #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
:- query(t); numGoal(eq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) != #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
:- query(t); numGoal(neq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) = #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Sequential horizon encoding -- DISJUNCTIVE layer.
%
%   owns:     orGroup/2 orDisjunct/5 orDisjunctId/3 orDisjunctNum/6 orDisjunctSub/4
%             goalOrGroup/1 goalOrDisjunct/4 goalOrDisjunctId/2 goalOrDisjunctNum/5
%             goalOrDisjunctSub/3
%   requires: core (holds/3, occurs/2, query/1)
%             numeric, but only for the orDisjunctNum/goalOrDisjunctNum rules --
%             they are guarded by `#defined` numval/numConst/numTerm and inert without it,
%             so a task with disjunctions but no arithmetic needs core only.
%
% This layer also covers `exists` and nested/quantified disjunctions, which the
% encoder emits into the same vocabulary; see the group/disjunct discussion below.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Pin the current program part; see the note in core.lp.
#program base.
#defined orGroup/2.
#defined orDisjunct/5.
#defined orDisjunctId/3.
#defined orDisjunctNum/6.
#defined orDisjunctSub/4.
#defined goalOrGroup/1.
#defined goalOrDisjunct/4.
#defined goalOrDisjunctId/2.
#defined goalOrDisjunctNum/5.
#defined goalOrDisjunctSub/3.
% Supplied by the numeric layer; the *Num rules below are inert without it
% (no numConst/numTerm facts exist to fire them).
#defined numval/3.
#defined numConst/2.
#defined numTerm/3.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Disjunctive preconditions (and disjunctive conditions of conditional effects)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program step(t).
% precondition/3 facts are read conjunctively, which is what lets a `forall` be
% emitted as one rule with its variable ranged by the grounder. A disjunction
% cannot be stated that way, so it gets its own vocabulary: an action carries one
% orGroup/2 per disjunctive condition, each holding orDisjunct/5 literals grouped
% by disjunct. At least one disjunct has to hold, and a disjunct holds when every
% literal in it does. An `exists` is the same thing with the disjuncts indexed by
% the quantified variable's binding, so the grounder enumerates them. A disjunct's
% numeric literals are orDisjunctNum/6 (checked as a difference #sum over numval, like a numeric
% precondition), and orDisjunctId/3 declares the disjunct itself so one made only
% of numeric literals is enumerated as well.
%
% A `forall` over a disjunction carries its variable in the group term, so it is
% one group per binding and the constraint below demands every one of them.
% A disjunction *nested* in a disjunct is a group of its own, declared without an
% orGroup/2 fact (nothing forces it by itself) and required by the orDisjunctSub/4
% atom of the disjunct that owns it -- which is how the flat vocabulary states an
% arbitrarily nested condition. The negative loop between orGroupHolds/3 and
% orDisjunctFails/4 is only apparent: a subgroup is strictly nested inside its
% parent, so no ground instance ever depends on itself.
%
% The `orGroup(Effect, G)` groups of a conditional effect are read by core's
% caused/3 rule rather than by the constraint here, which is guarded by occurs/2.
orDisjunctFails(A,G,D,t) :- orDisjunct(A,G,D,Variable,Value); not holds(Variable,Value,(t-1)).
orDisjunctFails(A,G,D,t) :- orDisjunctSub(A,G,D,SubGroup); not orGroupHolds(A,SubGroup,t).
% A disjunct's numeric literal is judged like a numeric precondition
% (numeric.lp): the two sides' difference as one #sum over numval against the
% constants' gap, one ground rule per literal and step -- never a join of two
% reified values, whose instances multiply with the reachable value range.
orDisjunctFails(A,G,D,t) :- orDisjunctNum(A,G,D,lt,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) <= #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
orDisjunctFails(A,G,D,t) :- orDisjunctNum(A,G,D,le,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) < #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
orDisjunctFails(A,G,D,t) :- orDisjunctNum(A,G,D,eq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) != #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
orDisjunctFails(A,G,D,t) :- orDisjunctNum(A,G,D,neq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) = #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,(t-1)); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,(t-1)) }.
orGroupHolds(A,G,t) :- orDisjunctId(A,G,D); not orDisjunctFails(A,G,D,t).
:- occurs(A,t); orGroup(A,G); not orGroupHolds(A,G,t).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Disjunctive goals
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program check(t).
% Read exactly as disjunctive preconditions are, but against the state at the
% goal step rather than the one before the action.
goalDisjunctFails(G,D,t) :- goalOrDisjunct(G,D,Variable,Value); not holds(Variable,Value,t).
goalDisjunctFails(G,D,t) :- goalOrDisjunctSub(G,D,SubGroup); not goalOrGroupHolds(SubGroup,t).
goalDisjunctFails(G,D,t) :- goalOrDisjunctNum(G,D,lt,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) <= #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
goalDisjunctFails(G,D,t) :- goalOrDisjunctNum(G,D,le,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) < #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
goalDisjunctFails(G,D,t) :- goalOrDisjunctNum(G,D,eq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) != #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
goalDisjunctFails(G,D,t) :- goalOrDisjunctNum(G,D,neq,E1,E2); numConst(E1,C1); numConst(E2,C2); (C2-C1) = #sum { (X*K),V,1: numTerm(E1,K,V), numval(V,X,t); -(X*K),V,2: numTerm(E2,K,V), numval(V,X,t) }.
goalOrGroupHolds(G,t) :- goalOrDisjunctId(G,D); not goalDisjunctFails(G,D,t).
:- query(t); goalOrGroup(G); not goalOrGroupHolds(G,t).



%% ------- polyscene/budget.lp -------
%% budget.lp -- the realism budget: the one reader of implausibility/4 (v4).
%%
%% THE PLAUSIBILITY GATE'S ADMITTING SIDE. The engine owns a single
%% budget constraint -- reified implausibility charges summed per
%% pool, query-gated, capped by the domain's declared poolCap;
%% families never trade off across pools. And the ordinariness
%% tiebreak at the very bottom of the objective stack (tier_polish):
%% among stories every tier above has tied, prefer the one that spends
%% the least implausibility. That tiebreak is this layer's ONE
%% preference -- the gate itself attaches no score.
%%
%% The canary: a family that fires outside every declared pool is a
%% silent hole in the domain's budget map -- its charges count toward
%% nothing but the tiebreak, so a story can tell that family for free.
%% unpooledFamily/1 shows the hole whenever the domain declares pools
%% at all, and `-c strict_pools=1` turns it into a hard error for CI.
%%
%% implausibility/4 is a shared bus with several writers (plausibility.lp
%% and the topic; more return with their layers) and exactly this one
%% reader. Its #defined declaration lives in interface.lp, not here.
%% Reads the interface (poolCap, inPool). Depends on tuning.lp
%% (tier_polish, polish_sign, stress, strict_pools).

%% ========================================================================
#program base.

#show implausibility/4.

%% ========================================================================
#program check(t).

% the ordinariness tiebreak, at the very bottom of the stack: among
% stories the tiers above have tied, prefer the one that spends the
% least implausibility. polish_sign (tuning.lp) is the wild-card
% switch: at -1 the same tiebreak prefers the MOST implausible telling
% the budgets admit -- the black-swan hunt -- and the tiers above
% stand untouched.
#minimize { W*polish_sign@tier_polish,F,R,TT : implausibility(F,R,TT,W) }.

% --- the budget schema ---------------------------------------------------
% one hard cap per pool the domain declares; families never trade off
% across pools. F rides in the tuple so pooling can never merge
% charges that were distinct within a family. stress (tuning.lp) is
% the leash: every declared cap is read at stress percent -- 100 (the
% default) is the domain's own budgets to the unit, 0 forbids pooled
% implausibility outright (the most conventional telling, or UNSAT --
% itself a finding), 300 is the wild-card sweep's triple leash.
:- query(t), poolCap(P,B,t),
   #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > (B*stress)/100.

% --- the canary ----------------------------------------------------------
% a family charged outside every pool, shown so a run wears the hole
% on its sleeve. Gated on the domain declaring pools at all, so a
% minimal topic with no budgets stays quiet.
unpooledFamily(F) :- query(t), implausibility(F,_,_,_), inPool(_,_),
                     not inPool(F,_).
#show unpooledFamily/1.
:- strict_pools = 1, unpooledFamily(_).


%% ------- polyscene/chain.lp -------
%% chain.lp -- the causal chain, mechanism only (v4).
%%
%% Which beat leans on which earlier beat. Derives supports/grounded/
%% chainEdge and NOTHING else: no charge, no objective. Two readers so
%% far -- consistency.lp (diachronic internal consistency: every
%% non-opening beat must be grounded) and relevance.lp (the strict
%% form's backward closure). The depth/2 derivation and its objective
%% return with the roles layer.
%%
%% Reads planner predicates (caused/3, modified/2, occurs/2,
%% precondition/3, numEffect/3, numAssign/3, numPrecondition/4, and the
%% disjunctive layer's orDisjunct/5 + orDisjunctFails/4) and the
%% interface (resourceOf). Builds on reification (actor). Depends on
%% tuning.lp (chain_or).
%%
%% chainEdge/2 is a shared bus: this module writes the mechanical edge
%% (supports); the topic -- and the driver bus, when re-admitted --
%% write narrative edges.
%%
%% The disjunctive seam (closed in v2) is kept: a beat licensed
%% through a disjunctive condition grounds a support edge from each
%% HOLDING disjunct of a required (top-level) group. `-c chain_or=0`
%% restores the conjunctive-only chain.
%%
%% Still-open numeric seam (inherited): readsNumeric below recognizes
%% only single-fluent comparison sides (expr(V,C)); a guard comparing
%% a SUM of fluents grounds no numeric support edge. Closing it means
%% unpacking the sum's terms -- a deliberate widening, not made in
%% passing.

#defined orGroup/2.
#defined orDisjunct/5.
#defined orDisjunctFails/4.
#defined bounded/1.       % scenario-core.lp defines it; #defined keeps
                          % a subset load without that module grounding
% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numPrecondition/4.
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.

%% ========================================================================
#program base.

% numeric reads, for the causal chain: which numeric variables an
% action's guards lean on
readsNumeric(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
readsNumeric(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

%% ========================================================================
#program step(t).

% the causal chain: T1 wrote (V, Val) and nothing has touched V since
% -- as of t, T1's mark still stands; the beat at t is grounded when
% it reads a standing mark or leans on a resource an earlier beat
% moved

% written/2: the planner already projects modified(V,t) from caused/3,
% so restricting that to non-numeric variables derives written/2
% without re-projecting caused/3. (standingWrite below is deliberately
% NOT folded into the planner's holds/3 inertia: it carries the
% writing timestep as provenance, which holds/3 does not.)
written(V,t)     :- modified(V,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).

% the disjunctive edge: the beat's or-condition is satisfied through a
% holding disjunct one of whose literals is an earlier beat's standing
% mark. The orGroup(A,G) literal holds the edge to TOP-LEVEL groups --
% the ones the occurs constraint actually forces.
supports(T1,t) :- chain_or = 1, occurs(A,t), orGroup(A,G),
                  orDisjunct(A,G,D,V,Val), not orDisjunctFails(A,G,D,t),
                  standingWrite(V,Val,T1,t-1).

% a nonzero delta writes an UNBOUNDED variable unconditionally; on a
% declared scale (numBound -> bounded, scenario-core.lp) the delta
% saturates, so the write only counts where the number actually moved
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
wroteNumeric(V,t)  :- caused(V,Val,t), numVariable(V), bounded(V),
                      not holds(V,Val,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).
% a numeric read grounds the beat on the earlier beat that moved it --
% EXCEPT a SELF-INFLICTED one: a repeat actor reading its OWN resource
% after it earlier spent that same resource is leaning on a
% self-attribute, not answering an earlier beat. resourceOf/2 (which
% numeric variable is whose) is the domain's; absent it, nothing is
% excluded.
selfInflictedNumeric(V,T1,t) :- actor(C,t), actor(C,T1), resourceOf(V,C).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t,
                  not selfInflictedNumeric(V,T1,t).
grounded(t)    :- supports(_,t).

% the chain: the domain's ledger supplies the narrative edges; the
% mechanical edge is the causal chain -- the beat reads a standing
% mark an earlier beat left
chainEdge(TT,t) :- supports(TT,t).


%% ------- polyscene/consistency.lp -------
%% consistency.lp -- internal consistency (v4, NEW).
%%
%% The scenario literature's second quality requirement, in its two
%% distinct halves:
%%
%% 1. SYNCHRONIC (state-wise): the consistency matrix of the German
%%    school (von Reibnitz; Gausemeier's scenario technique) --
%%    pairwise compatibility between the projections of key factors.
%%    The planner prevents contradictions reachable through action
%%    effects, but two individually-reachable states that are jointly
%%    absurd co-exist happily unless someone says otherwise. The
%%    matrix says otherwise, as DATA:
%%
%%      incompatible(V1, B1, V2, B2)      no state of the telling has
%%                                        boolean V1 at B1 while V2 is
%%                                        at B2 (B in {true, false})
%%      incompatibleAtLeast(V1,K1,V2,K2)  ...the numeric "both high"
%%                                        form: no state has V1 >= K1
%%                                        while V2 >= K2
%%
%%    Checked at EVERY state, t=0 included -- an initial state that
%%    violates the matrix is UNSAT outright, which is a finding about
%%    the world model, delivered loudly. Well-formedness is enforced
%%    (a row naming an unknown variable or a value outside
%%    {true,false} is UNSAT), the loud failure a constraint owes.
%%
%%    A free second service: the analyst's OTHER declarations are
%%    cross-checked against the matrix -- an end state or trend that
%%    contradicts a declared incompatibility is UNSAT before any
%%    story is told.
%%
%% 2. DIACHRONIC (story-wise): causal connectedness -- van der
%%    Heijden's "events connected by cause-effect logic", Aristotle's
%%    charge against the episodic plot. Every beat past the opener
%%    must be GROUNDED (chain.lp): it reads a standing mark an earlier
%%    beat wrote, leans on a resource an earlier beat moved, or is
%%    answered by a topic-declared narrative edge (chainEdge is an
%%    open bus). Two regimes, one knob:
%%
%%      -c connected=1 (default)  HARD: an ungrounded non-opening beat
%%                                is not a scenario. UNSAT is the
%%                                answer "no connected telling exists".
%%      -c connected=0            BUDGETED: the v3 `episodic` charge
%%                                in the `continuity` family instead
%%                                -- for domains whose support edges
%%                                the chain cannot yet see (the known
%%                                numeric-sum seam; missing narrative
%%                                edges). Map `continuity` into a pool
%%                                like any family.
%%
%% Reads planner facts (holds/3, variable/1, numval/3, numVariable/1),
%% chain.lp (grounded) and core (acted). Depends on tuning.lp
%% (connected, w_loose_thread).

#defined numval/3.        % the planner's numeric layer, absent in a
#defined numVariable/1.   % boolean-only task
#defined grounded/1.      % chain.lp

%% ========================================================================
#program base.

% well-formedness: a matrix row must name compiled variables and
% boolean values -- fail LOUD, not quiet
:- incompatible(V1,_,_,_), not variable(V1).
:- incompatible(_,_,V2,_), not variable(V2).
:- incompatible(_,B,_,_),  B != true, B != false.
:- incompatible(_,_,_,B),  B != true, B != false.
:- incompatibleAtLeast(V1,_,_,_), not numVariable(V1).
:- incompatibleAtLeast(_,_,V2,_), not numVariable(V2).

% the variables the matrix watches (keeps the at/3 projection tiny)
watched(V) :- incompatible(V,_,_,_).
watched(V) :- incompatible(_,_,V,_).

% the watched variables' reading at the initial state, closed-world
at(V,true,0)  :- watched(V), holds(V, value(V,true), 0).
at(V,false,0) :- watched(V), not holds(V, value(V,true), 0).

% the matrix, at the open
:- incompatible(V1,B1,V2,B2), at(V1,B1,0), at(V2,B2,0).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,0), numval(V2,X2,0),
   X1 >= K1, X2 >= K2.

%% ========================================================================
#program step(t).

at(V,true,t)  :- watched(V), holds(V, value(V,true), t).
at(V,false,t) :- watched(V), not holds(V, value(V,true), t).

% the matrix, at every state the telling passes through
:- incompatible(V1,B1,V2,B2), at(V1,B1,t), at(V2,B2,t).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,t), numval(V2,X2,t),
   X1 >= K1, X2 >= K2.

%% ========================================================================
#program check(t).

% --- diachronic: one telling, not an anthology ---------------------------
% every beat either follows from an earlier beat's consequences
% (grounded) or starts a new thread; the opener is free
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.

% the hard regime (default): a further thread-start is not a scenario
:- connected = 1, query(t), acted(TT), not grounded(TT),
   firstBeat(TF), TT > TF.

% the budgeted regime: the v3 charge, verbatim. "Episodic" after
% Aristotle, Poetics IX: a plot whose episodes "succeed one another
% without probable or necessary sequence". The weight const keeps its
% historical name (w_loose_thread).
implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
    connected != 1, query(t), acted(TT), not grounded(TT),
    firstBeat(TF), TT > TF.


%% ------- polyscene/drivers.lp -------
%% drivers.lp -- the driver bus, and the generic driver menu (v4).
%%
%% Motivation with provenance. v1 asked a topic to write THREE things
%% for every reason it found for a beat: driven/3 (to silence the
%% conciliation gate), drivenBy/2 (the shown ledger) and -- when the
%% reason cited an earlier beat -- chainEdge/2 (the narrative edge into
%% the causal chain). The cameo topic spells that as pairs of rules
%% with duplicated bodies, once per driver. v2 collapses the three into
%% ONE write on the driver/5 bus:
%%
%%   driver(S, T, Reason, Cites, t)
%%
%% where Cites is the told beat the reason leans on, or `none` for a
%% reason read off standing state. The bus rules below fan it out. The
%% v1 predicates stay open for direct writes, so nothing breaks.
%%
%% The GENERIC MENU (enable(drivers)) is the half of the cameo driver
%% menu that never named a domain fluent -- every driver expressible
%% in interface vocabulary alone. A topic that enables it keeps only
%% its irreducibly topical drivers (named fluents: leadership change,
%% domestic unrest, occupation, aid ties) and writes those to the bus.
%%
%% Reads the interface (directed, actionSign, actionIntensity via
%% world's shapes, capacity, stanceAt, motive via world's stakes,
%% brokerSymClass via world's brokered) and world.lp (warmBeat,
%% coerciveBeat, quarrelClosed, pressureStanding, liveMark,
%% affiliativeStake, interacted, maxStanceRank) and plausibility.lp
%% (motiveDriven -- backward-looking, so the recursion through
%% negation stays stratified by time). Depends on tuning.lp
%% (hurt_floor, strain_floor) and, since round 2, on perception.lp
%% (believedHolds2 -- the fluent-state drivers read the acting
%% actor's believed world; with no perception data declared they are
%% bit-identical to their truth-based originals).

%% ========================================================================
#program base.

#show drivenBy/2.

% the believed board at the OPEN (beat 1 reads state 0; steppedOver
% cannot exist before any beat, so the marks are simply the believed
% standing ones)
believedLiveMark(A,F,X,Y,0) :- believedHolds2(A,F,X,Y,0), pressureMark(F).
believedTopRung(A,X,Y,0)    :- believedHolds2(A,L,X,Y,0), ladderRank(L,R),
                               maxStanceRank(R).
believedPressure(A,X,Y,0)   :- believedLiveMark(A,_,X,Y,0).
believedPressure(A,X,Y,0)   :- believedTopRung(A,X,Y,0).
believedFoe(A,S,U,0) :- believedHolds2(A,L,S,U,0), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,0) :- believedHolds2(A,L,U,S,0), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,0) :- believedPressure(A,U,S,0), agent(S), enable(drivers).

%% ========================================================================
#program step(t).

%% ---- the bus ------------------------------------------------------------
driven(S,T,t)   :- driver(S,T,_,_,t).
drivenBy(t,R)   :- driver(_,_,R,_,t).
chainEdge(TT,t) :- driver(_,_,_,TT,t), TT != none, TT < t.

%% ---- the generic menu (enable(drivers)) ---------------------------------
%% Every driver below reads: a conciliatory beat S -> T at t, and a
%% reason. Reasons that cite a told beat carry its timestep and so
%% also thread the causal chain.

% the quarrel on record: T pressured S earlier (and no settlement has
% closed it since) -- S's warmth answers the pressure; or S's own
% campaign on T -- the thaw is S banking its gains
driver(S,T,told_pressure(T,S),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(T,S,TT), TT < t,
    not quarrelClosed(T,S,TT,t).
driver(S,T,own_campaign(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(S,T,TT), TT < t,
    not quarrelClosed(S,T,TT,t).

%% ---- the believed world (round 2: belief-aware drivers) -----------------
%% The four drivers below that read FLUENT STATE (standing pressure,
%% stances) are evaluated against the ACTING ACTOR'S believed world
%% (perception.lp's believedHolds2): a reason resting on marks the
%% actor cannot see goes quiet (the fog applies to motivation, not
%% just executability), and a reason true only in the actor's head
%% fires with the reason MARKED believed(...) on the ledger. Where no
%% misperception stands, believed equals true and every rule below is
%% bit-identical to its truth-based original. Event-history drivers
%% (told_pressure, own_campaign, reciprocity, thread,
%% brokered_channel) stay truth-based: they cite beats the actor
%% stood in or public tellings. The capacity drivers (mutual_hurt,
%% told_losses, strain) stay truth-based until numeric beliefs exist.

% pressure and stances, as the believer sees them (the settlement
% ledger stays truth-based: settling is public theater)
believedLiveMark(A,F,X,Y,t) :- believedHolds2(A,F,X,Y,t), pressureMark(F),
                               not steppedOver(F,X,Y,t).
believedTopRung(A,X,Y,t)    :- believedHolds2(A,L,X,Y,t), ladderRank(L,R),
                               maxStanceRank(R).
believedPressure(A,X,Y,t)   :- believedLiveMark(A,_,X,Y,t).
believedPressure(A,X,Y,t)   :- believedTopRung(A,X,Y,t).
believedFoe(A,S,U,t) :- believedHolds2(A,L,S,U,t), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,t) :- believedHolds2(A,L,U,S,t), ladderRank(L,R),
                        R >= hostile_rank, agent(S), enable(drivers).
believedFoe(A,S,U,t) :- believedPressure(A,U,S,t), agent(S), enable(drivers).

% standing pressure: S conciliates because it BELIEVES T's posture on
% it is live -- plain reason when the pressure is also real, marked
% when it stands only in S's head
driver(S,T,under_pressure(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedPressure(S,T,S,t-1),
    pressureStanding(T,S,t-1).
driver(S,T,believed(under_pressure(T,S)),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedPressure(S,T,S,t-1),
    not pressureStanding(T,S,t-1).

% the bond: one of the pair plays for good relations with the other
driver(S,T,bond(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(S,T).
driver(S,T,bond(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(T,S).

% reciprocity: T warmed to S earlier, and that beat itself had a reason
driver(S,T,reciprocity(T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), warmBeat(T,S,TT), TT < t,
    motiveDriven(TT).

% the hurting stalemate, and its one-sided readings
driver(S,T,mutual_hurt(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X,t-1), X <= hurt_floor, capacity(T,Y,t-1), Y <= hurt_floor.
driver(S,T,told_losses(S),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X0,0), capacity(S,X1,t-1), X1 < X0.
driver(S,T,strain(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), capacity(S,X,t-1), X <= strain_floor.

% the board's geometry: a shared enemy; too many enemies; a second
% front already burning -- all as the ACTOR believes the board stands
% (the truth-based foeOf/topStance are kept for the marked/plain split)
foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(S,U,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(U,S,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), pressureStanding(U,S,t-1).
driver(S,T,common_foe(U),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    believedFoe(S,S,U,t-1), believedFoe(S,T,U,t-1),
    foeOf(S,U,t), foeOf(T,U,t), U != S, U != T.
driver(S,T,believed(common_foe(U)),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    believedFoe(S,S,U,t-1), believedFoe(S,T,U,t-1),
    not sharedFoeTruly(S,T,U,t), U != S, U != T.
sharedFoeTruly(S,T,U,t) :- warmBeat(S,T,t), foeOf(S,U,t), foeOf(T,U,t).

trulyEncircled(S,t) :- enable(drivers), warmBeat(S,_,t),
                       3 <= #count{ U : foeOf(S,U,t) }.
driver(S,T,encircled(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), trulyEncircled(S,t),
    3 <= #count{ U : believedFoe(S,S,U,t-1) }.
driver(S,T,believed(encircled(S)),none,t) :-
    enable(drivers), warmBeat(S,T,t), not trulyEncircled(S,t),
    3 <= #count{ U : believedFoe(S,S,U,t-1) }.

topStance(S,U,t) :- enable(drivers), stanceAt(S,U,R,t-1), maxStanceRank(R).
topStance(S,U,t) :- enable(drivers), stanceAt(U,S,R,t-1), maxStanceRank(R).
believedSecondFront(S,U,t) :- enable(drivers), believedTopRung(S,S,U,t-1).
believedSecondFront(S,U,t) :- enable(drivers), believedTopRung(S,U,S,t-1).
driver(S,T,second_front(S,U),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedSecondFront(S,U,t),
    topStance(S,U,t), U != T, U != S.
driver(S,T,believed(second_front(S,U)),none,t) :-
    enable(drivers), warmBeat(S,T,t), believedSecondFront(S,U,t),
    not topStance(S,U,t), U != T, U != S.

% the running thread: the pair already shared a beat that had a reason
driver(S,T,thread(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), interacted(S,T,TT), TT < t,
    motiveDriven(TT).

% the brokered channel: a mediation of the pair stands open, and the
% credit names the broker of the LATEST channel (an earlier broker
% never outranks a later one)
channelSuperseded(S,T,TT,t) :- enable(drivers), brokered(_,S,T,TT),
    brokered(_,S,T,TT2), TT < TT2, TT2 < t.
driver(S,T,brokered_channel(M),TT,t) :-
    enable(drivers), warmBeat(S,T,t), brokered(M,S,T,TT), TT < t,
    not channelSuperseded(S,T,TT,t).


%% ------- polyscene/driving-forces.lp -------
%% driving-forces.lp -- driving forces, inherited from the scenario planning
%% literature (v4, NEW).
%%
%% The intuitive-logics school (Wack's Shell practice; Schwartz, "The
%% Art of the Long View"; van der Heijden, "Scenarios: The Art of
%% Strategic Conversation"; Schoemaker) generates scenarios by sorting
%% the driving forces behind a focal question along impact and
%% uncertainty. Only the two classes that survive that ranking shape
%% the scenario set, and both have exact logic-program counterparts:
%%
%%   HIGH IMPACT, LOW UNCERTAINTY -> PREDETERMINED ELEMENTS: forces
%%     already in motion that play out in EVERY scenario -- Wack's
%%     "rain that has already fallen in the mountains". Inherited here
%%     as hard conditions every telling must carry: a locked trend
%%     (trend/2) or an event already in the pipeline (inevitable/1,
%%     inevitableOn/3).
%%
%%   HIGH IMPACT, HIGH UNCERTAINTY -> CRITICAL UNCERTAINTIES: the axes
%%     on which the scenarios of a set DIFFER (the classic 2x2 scenario
%%     matrix crosses two of them). Resolving one uncertainty into one
%%     named outcome is MECHANICALLY a hard condition on the closing
%%     state -- the same constraint as v3's backcasting anchor, renamed
%%     to the literature (the scenario END STATE): one engine run per
%%     outcome (per cell of the matrix) generates the contrasting set.
%%
%% (Low-impact forces are the literature's background noise: dropped
%% from the exercise, so nothing here represents them.)
%%
%% Every instrument arrives as DATA: declared per run through the
%% facts channel (Topic.facts(), task.extra_facts), inert when absent.
%% All are CONSTRAINTS, so a mis-spelled declaration fails LOUD
%% (UNSAT) -- a hard constraint owes its author the loud failure --
%% and UNSAT itself is an answer: the world as modeled admits no
%% telling in which the declared certainties and the resolved
%% uncertainty coexist.
%%
%% Reads planner predicates (holds/3, numval/3) and reification
%% (eventName, told). Needs no consts.

#defined numval/3.        % the planner's numeric layer, absent in a
                          % boolean-only task

%% ========================================================================
#program check(t).

%% ---- predetermined elements ---------------------------------------------
% the locked trend: compiled numeric variable V closes strictly above
% (up) / below (down) its opening value. Met only when both endpoint
% reads exist and move the stated way, so a trend naming no numeric
% variable is UNSAT, the loud failure.
trendMet(V,up)   :- query(t), trend(V,up),   numval(V,X0,0), numval(V,X1,t), X1 > X0.
trendMet(V,down) :- query(t), trend(V,down), numval(V,X0,0), numval(V,X1,t), X1 < X0.
:- query(t), trend(V,D), not trendMet(V,D).

% the event in the pipeline: some beat of the named class is told
% somewhere in the window -- the WHEN stays the solver's to choose,
% which is what separates a predetermined element from a scripted one
classTold(C) :- query(t), inevitable(C), eventName(C,_).
:- query(t), inevitable(C), not classTold(C).

% ...and its directed form, on the principals' normal form (told/4):
% some C-class beat by S on T
pairTold(C,S,T) :- query(t), inevitableOn(C,S,T), told(C,S,T,_).
:- query(t), inevitableOn(C,S,T), not pairTold(C,S,T).

%% ---- critical uncertainties, resolved -----------------------------------
% boolean: the compiled variable V closes true / closes false. The
% closed world is read through `not holds(...true...)`, so an end state
% needs no explicit false atom to check against -- and an end state that
% names no compiled variable at all is UNSAT.
:- query(t), endState(V,true),  not holds(V, value(V,true), t).
:- query(t), endState(V,false),     holds(V, value(V,true), t).

% numeric: V closes at or above / at or below the stated level
endStateFloorMet(V,K) :- query(t), endStateAtLeast(V,K), numval(V,X,t), X >= K.
endStateCeilMet(V,K)  :- query(t), endStateAtMost(V,K),  numval(V,X,t), X <= K.
:- query(t), endStateAtLeast(V,K), not endStateFloorMet(V,K).
:- query(t), endStateAtMost(V,K),  not endStateCeilMet(V,K).


%% ------- polyscene/environment.lp -------
%% environment.lp -- the world's own motion (v4, NEW).
%%
%% Until now the world moved only when an actor moved: every state
%% change rode a beat. But the scenario literature's driving forces
%% are substantially EXOGENOUS -- economies drift, elections arrive on
%% schedule, attrition accumulates whether or not anyone acts. Wack's
%% predetermined element is a future already in motion; v4's trend/2
%% could only DEMAND that future, leaving the story to arrange it
%% through beats. This module supplies the MECHANISM: declared
%% dynamics that play out on their own. The doctrine split:
%%
%%   driving-forces.lp     the analyst's claims about the future -- hard
%%                 constraints, loud when unmeetable
%%   environment.lp  the world model of autonomous change -- quiet
%%                 mechanism, judged by nothing (nothing chose)
%%
%% A predetermined element is then typically both: a drift row (the
%% mechanism) and a trend row (the analyst's check that it plays out).
%%
%% The tables (interface.lp declares them; all inert when absent):
%%
%%   drift(V, D, P)          numeric V moves by D every P steps
%%   driftWhile(V, D, P, W)  ...only while compiled boolean W holds
%%                           (read at t-1, the state the step found)
%%   scheduledEvent(E, TT)         named exogenous event E occurs at step TT
%%   eventSets(E, V, B)      E sets boolean V to B (true|false)
%%   eventAdds(E, V, D)   E moves numeric V by D
%%
%% Because both channels are facts, they serve two authors: the TOPIC
%% ships standing dynamics (attrition, recovery, the electoral
%% calendar), and the ANALYST injects per-run shocks -- the
%% literature's wild card as an event.
%%
%% SEMANTICS (the four decisions, resolved):
%%   1. BEAT WINS: if the occurring action's effect tables claim V at
%%      t, every exogenous write to V defers that step -- agency over
%%      momentum. (A conditional effect claims its variable even when
%%      its condition fails: conservative, and safe.)
%%   2. THE WORLD DOES NOT PAUSE: dynamics run to the horizon whether
%%      or not the telling has stopped -- the close includes trailing
%%      drift, which is exactly what "already in motion" means.
%%   3. NOTHING IS CHARGED: drift and scheduled events are declared
%%      certainties; the plausibility families judge choices. Beats
%%      REACTING to them are judged as ever.
%%   4. THE BUS IS SHARED: exogenous change writes through caused/3,
%%      so planner inertia persists its marks, numval reads drifted
%%      values, numBound saturates deltas, and the causal chain
%%      grounds beats on exogenous marks with no chain.lp edit. The
%%      read-backs worldMoved/2 and happened/2 let the layers that must
%%      NOT credit the world's motion to the story (beatMoved,
%%      own_goal, the relevance floor) subtract it.
%%
%% A same-value boolean exo write is suppressed: re-asserting standing
%% truth is no write, so it neither severs chain provenance nor reads
%% as motion.
%%
%% KNOWN LIMIT: an eventSets that flips a ladder-ranked stance fluent
%% will read as stance motion to the pacing family (shiftN does not
%% know the writer). Numeric drift -- the common case -- is unaffected.
%%
%% Reads task facts (postcondition/4, numEffect/3, numAssign/3,
%% variable/1, numVariable/1), planner state (holds/3), core
%% (bounded). Needs no consts.

#defined drift/3.         % interface tables
#defined driftWhile/4.
#defined scheduledEvent/2.
#defined eventSets/3.
#defined eventAdds/3.
#defined postcondition/4. % the compiled task's effect table
#defined numEffect/3.     % the numeric planner layer, absent in a
#defined numAssign/3.     % boolean-only task
#defined numVariable/1.
#defined bounded/1.       % scenario-core.lp

%% ========================================================================
#program base.

% well-formedness, loud: a dynamic naming no compiled variable is an
% authoring error, not an inert row
:- drift(V,_,_),        not numVariable(V).
:- driftWhile(V,_,_,_), not numVariable(V).
:- driftWhile(_,_,_,W), not variable(W).
:- eventSets(_,V,_),    not variable(V).
:- eventSets(_,_,B),    B != true, B != false.
:- eventAdds(_,V,_), not numVariable(V).
:- drift(_,_,P),        P < 1.   % a cadence must be a cadence
:- driftWhile(_,_,P,_), P < 1.

%% ========================================================================
#program step(t).

% the beat's claim on a variable (the conflict guard): the occurring
% action's effect tables, boolean and numeric
beatWrote(V,t) :- occurs(A,t), postcondition(A,_,V,_).
beatWrote(V,t) :- occurs(A,t), numEffect(A,V,_).
beatWrote(V,t) :- occurs(A,t), numAssign(A,V,_).

% the schedule fires
happened(E,t) :- scheduledEvent(E,t).

%% ---- boolean exogenous writes -------------------------------------------
% beat wins; a same-value write is suppressed (no spurious provenance)
worldCaused(V, value(V,true), t)  :- happened(E,t), eventSets(E,V,true),
                                   not beatWrote(V,t),
                                   not holds(V, value(V,true), t-1).
worldCaused(V, value(V,false), t) :- happened(E,t), eventSets(E,V,false),
                                   not beatWrote(V,t),
                                   holds(V, value(V,true), t-1).
% two events writing V opposite ways in one step is an authoring error
:- worldCaused(V,Val1,t), worldCaused(V,Val2,t), Val1 != Val2.
caused(V,Val,t) :- worldCaused(V,Val,t).

%% ---- numeric exogenous writes -------------------------------------------
% what is due this step: drift on its cadence (R tags the row, so two
% rows of equal delta both count in the sum below)...
driftDue(V,uncond,D,t) :- drift(V,D,P), (t \ P) = 0.
driftDue(V,W,D,t)      :- driftWhile(V,D,P,W), (t \ P) = 0,
                          holds(W, value(W,true), t-1).
% ...plus scheduled events; beat wins over all of it
worldShiftDue(V,t) :- driftDue(V,_,_,t),                 not beatWrote(V,t).
worldShiftDue(V,t) :- happened(E,t), eventAdds(E,V,_), not beatWrote(V,t).
worldDelta(V,TD,t) :- worldShiftDue(V,t),
    TD = #sum{ D,R : driftDue(V,R,D,t) ;
               D,ev(E) : happened(E,t), eventAdds(E,V,D) }.

% ...onto the bus, saturating exactly as scenario-core's action deltas do
caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  not bounded(V).
caused(V, value(V, X + TD), t) :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, UB),
                                  X + TD >= LB, X + TD <= UB.
caused(V, value(V, LB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, LB, _), X + TD < LB.
caused(V, value(V, UB), t)     :- worldDelta(V,TD,t),
                                  holds(V, value(V, X), t - 1),
                                  numBound(V, _, UB), X + TD > UB.

%% ---- read-backs ---------------------------------------------------------
% every exogenous write, for the layers that must not credit the
% world's motion to the story
worldMoved(V,t) :- worldCaused(V,_,t).
worldMoved(V,t) :- worldDelta(V,TD,t), TD != 0.

% chain integration: an unbounded numeric exo write leaves a mark a
% later beat's numeric read can answer (the bounded case rides
% chain.lp's caused-based clause already)
wroteNumeric(V,t) :- worldDelta(V,TD,t), TD != 0, not bounded(V).

#show happened/2.


%% ------- polyscene/interface.lp -------
%% interface.lp -- the seam between the scenario engine and a domain (v4).
%%
%% V4 starts over from the bare minimum: the engine layer is only the
%% HARD requirements a scenario must satisfy (scenario-core.lp), the
%% vocabulary a topic reads (reification.lp) and the mandatory script
%% block (runtime.lp). Everything judgmental -- plausibility families,
%% budgets, the causal chain, roles, objectives, packs, foresight --
%% is deliberately absent, to be re-added one layer at a time as it
%% earns its place.
%%
%% The engine never names a fluent or an action class. Everything it
%% knows about the world arrives through the predicates declared here;
%% a topic file supplies them. Swapping the topic file retargets the
%% whole engine with zero edits to it or to this file.
%%
%% Time convention: state-indexed predicates describe the WORLD STATE
%% at time t (t=0 is the initial state). Act-indexed predicates
%% describe the BEAT at step t (t >= 1).
%%
%% ========================================================================
%% TOPIC -> ENGINE. The minimal core asks the topic for exactly one
%% optional declaration:
%%
%%   numBound(V,LB,UB)  the compiled numeric variable V's declared
%%                      scale: constant-delta effects on V SATURATE at
%%                      LB and UB (scenario-core.lp) instead of running
%%                      off the scale. A SEMANTIC claim about the world;
%%                      also what caps the grounder's value range.
%%
#defined numBound/3.

%% ========================================================================
%% The driving-forces instruments (driving-forces.lp) -- the scenario planning
%% literature's impact-x-uncertainty classification of driving forces,
%% as data. PER-RUN facts -- their natural channel is the facts side
%% of a run (Topic.facts(), task.extra_facts), though a topic may ship
%% standing ones -- and every one is inert when absent. All are hard
%% CONSTRAINTS: a mis-spelled declaration fails LOUD (UNSAT).
%%
%% Predetermined elements (high impact, low uncertainty -- hold in
%% EVERY scenario):
%%
%%   trend(V, up|down)      the locked trend: compiled numeric variable
%%                          V closes strictly above (up) / below (down)
%%                          its opening value. V in the compiled
%%                          spelling, variable((@q("fluent"), args...)).
%%   inevitable(C)          the event in the pipeline: some C-class
%%                          beat is told somewhere in the window (the
%%                          WHEN stays the solver's).
%%   inevitableOn(C, S, T)  ...some C-class beat by S on T (told/4,
%%                          the principals' normal form).
%%
%% Critical uncertainties (high impact, high uncertainty -- the axes a
%% scenario SET differs on), resolved one outcome per run:
%%
%%   endState(V, true|false)  the telling must CLOSE with compiled
%%                          variable V at this value (also the
%%                          backcasting instrument: one run per cell
%%                          of the scenario matrix).
%%   endStateAtLeast(V, K)    ...the numeric forms: V closes at/above K,
%%   endStateAtMost(V, K)     respectively at/below K.
%%
#defined trend/2.
#defined inevitable/1.
#defined inevitableOn/3.
#defined endState/2.
#defined endStateAtLeast/2.
#defined endStateAtMost/2.

%% ========================================================================
%% The internal-consistency instruments (consistency.lp) -- the German
%% school's consistency matrix, as data. PER-RUN facts or standing
%% topic facts; inert when absent; a row naming an unknown variable or
%% a value outside {true,false} is UNSAT, the loud failure. Checked at
%% EVERY state, t=0 included.
%%
%%   incompatible(V1, B1, V2, B2)      no state has boolean V1 at B1
%%                                     while V2 is at B2.
%%   incompatibleAtLeast(V1,K1,V2,K2)  no state has numeric V1 >= K1
%%                                     while V2 >= K2.
%%
%% (The diachronic half of internal consistency -- every non-opening
%% beat grounded in the causal chain -- is structural, not declared:
%% see consistency.lp and the `connected` const in tuning.lp.)
%%
#defined incompatible/4.
#defined incompatibleAtLeast/4.

%% ========================================================================
%% The relevance instrument (relevance.lp) -- the focal question, as
%% data. Inert when absent; a focal declaration naming no compiled variable is
%% UNSAT.
%%
%%   focal(V)   a compiled variable the focal question is about.
%%                Declared: the telling must contain a beat that
%%                writes some focal variable (the floor); under
%%                `-c relevance_strict=1`, every told beat must lie
%%                in the backward chain-closure from the
%%                focal-writing beats.
%%
#defined focal/1.

%% ========================================================================
%% The exogenous dynamics (environment.lp) -- the world's own motion, as
%% data. TWO authors share these tables: the topic ships standing
%% dynamics (attrition, recovery, the electoral calendar), and the
%% analyst injects per-run shocks -- the literature's wild card as an
%% event. All inert when absent; a row naming no compiled variable is
%% UNSAT, the loud failure. Dynamics are MECHANISM, not instruments:
%% they are judged by nothing (nothing chose), the beat wins any
%% same-step write conflict, and the world does not pause when the
%% telling stops.
%%
%%   drift(V, D, P)          numeric V moves by D every P steps
%%   driftWhile(V, D, P, W)  ...only while compiled boolean W holds
%%   scheduledEvent(E, TT)         named exogenous event E occurs at step TT
%%                           (a step past the horizon simply never
%%                           fires -- topics may ship long calendars)
%%   eventSets(E, V, B)      E sets boolean V to B (true|false)
%%   eventAdds(E, V, D)   E moves numeric V by D
%%
#defined drift/3.
#defined driftWhile/4.
#defined scheduledEvent/2.
#defined eventSets/3.
#defined eventAdds/3.

%% ========================================================================
%% The strategy instruments (strategy.lp) -- the strategy under test,
%% wind-tunnelled. PER-RUN analyst facts; inert when absent; all hard
%% CONSTRAINTS (a strategy the world cannot execute is UNSAT -- it
%% does not survive contact). The scripted moves:
%%
%%   commit(A, TT)          the exact compiled action A is the beat
%%                          at TT (occurs/2 spelling).
%%   commitOn(C, S, T, TT)  some C-class beat by S on T at beat TT.
%%   refrain(C)             the forsworn move: no C-class beat told.
%%   refrainOn(C, S, T)     ...none by S on T.
%%   sitsOut(A)             the benched actor: A initiates no beat.
%%
%% ...and the standing policy (deterrence vocabulary): every telling
%% that crosses the line must answer it in the window; a crossing too
%% late to judge is waived. Both halves required, loudly.
%%
%%   redLine(P, C, S, T)      policy P's trigger: a C-class beat by
%%                            S on T crosses the line.
%%   response(P, C, X, Y, K)  crossing P demands a C-class beat by X
%%                            on Y within K beats.
%%
%% Read-back: crossed(P, TT) -- the crossings this telling contains.
%%
#defined commit/2.
#defined commitOn/4.
#defined refrain/1.
#defined refrainOn/3.
#defined sitsOut/1.
#defined redLine/4.
#defined response/5.
#defined crossed/2.       % strategy.lp (read-back)

%% ========================================================================
%% The perception instruments (perception.lp) -- actors' beliefs, as a
%% sparse divergence ledger: belief equals truth except where a
%% misperception stands. Two tables feed it; both inert when absent:
%%
%%   believes(A, V, B)   the ANALYST's instrument: principal A opens
%%                       believing boolean V is B ("Russia believes
%%                       the alliance will not respond"). Where it
%%                       diverges from the initial state, the
%%                       misperception stands from the open. LOUD on
%%                       a mis-spelled actor or variable; booleans
%%                       only in this round.
%%   covertClass(C)      the TOPIC's hidden classes: a C-class beat's
%%                       writes are seen only by the beat's initiator
%%                       (fog of war -- even the target may not know)
%%                       plus whoever the topic adds to sees/2.
%%   sees(A, t)          open bus: A witnessed the beat at t. The
%%                       engine writes the initiator; the topic adds
%%                       detection, intelligence-sharing, briefings.
%%
%% The charge lands in the `knowledge` family (pool it like any
%% other): a beat whose precondition reads a variable its actor
%% misperceives is priced at w_unknowable -- acting on what you could
%% not know. Generative flip side: the solver steers misperceiving
%% actors into beats consistent with their false beliefs.
%%
#defined believes/3.
#defined covertClass/1.
#defined sees/2.

%% ========================================================================
%% The plausibility layer (world.lp, plausibility.lp, budget.lp) -- what a
%% domain supplies for the engine to judge plausibility. The "must" is
%% not enforced: these are #defined, so a topic that omits one
%% silences every template reading it rather than failing to ground
%% -- the price of running against a subset of the engine.
%%
%%   agent(A)
%%     The principals: the entities whose pairwise dealings make the
%%     story. Needed because the compiled task also contains
%%     non-principal objects and every pair template must not range
%%     over them.
%%
%%   actionIntensity(Class, L) / actionSign(Class, pos|neutral|neg)
%%     The signed intensity ladder over action classes. pos = coercive
%%     (L >= 1 orders the ladder; the top rung, computed as the
%%     maximum L, is "war level"). neg = conciliatory. Unlisted
%%     classes are neutral background. Powers bolt, ladder_jump and
%%     the conciliation gate.
%%
%%   motive(Actor, Var, W)
%%     What an actor plays for (W > 0) or against (W < 0), on compiled
%%     world variables. Powers the own_goal charge.
%%
#defined agent/1.
#defined actionIntensity/2.
#defined actionSign/2.
#defined motive/3.

%% The world tables -- data from which world.lp derives the projection
%% predicates below. Every table is optional; an omitted table leaves
%% its projection to the topic (or silent).
%%
%%   tieRel(F)          dyadic fluents that count as a standing relation
%%                      -- world.lp derives tie/3 from them, both
%%                      directions.
%%   ladderRank(F, R)   the RANKED relation ladder: dyadic fluent F sits
%%                      at rung R (higher = more conflictual). world.lp
%%                      derives stanceAt/4; the top rung also reads as
%%                      standing pressure.
%%   pressureMark(F)    dyadic fluents that are a standing coercive
%%                      posture. world.lp runs the liveMark/steppedOver
%%                      ledger over them: a mark the pair's own
%%                      settlement stepped over stops counting.
%%   settlingClass(C)   classes whose telling CLOSES a quarrel on the
%%                      pair (ceasefire, the thaw classes). Powers the
%%                      liveMark ledger.
%%   capacityFluent(F)  the numeric function measuring each agent's
%%                      health. world.lp derives capacity/3 from it.
%%   dyadExempt(C)      classes whose first two arguments are NOT an
%%                      (actor, target) principal pair -- exempt from
%%                      world.lp's directed/4 default; the topic
%%                      supplies its own directed/4 rows for them.
%%
%%   tieFluent(F)       the affiliative subset of tieRel: a positive
%%                      motive on such a fluent reads "S wants good
%%                      relations with T". Powers the engine's derived
%%                      affiliativeStake/adversarialStake (world.lp),
%%                      which the bond driver reads.
%%
#defined tieRel/1.
#defined ladderRank/2.
#defined pressureMark/1.
#defined settlingClass/1.
#defined capacityFluent/1.
#defined tieFluent/1.
#defined dyadExempt/1.

%% The world projection -- the predicates the judgment layer actually
%% reads. With the tables above filled, world.lp derives every one; a
%% topic may also (or instead) supply them directly. Duplicated
%% derivation is harmless: same atoms.
%%
%%   tie(A, B, t)             some standing relation holds between A
%%                            and B in state t, either direction.
%%   stanceAt(A, B, R, t)     the pair's rung on the ranked ladder.
%%   pressureStanding(A,B,t)  A's standing coercive posture on B.
%%   capacity(Actor, X, t)    a scalar health/resource level in state t.
%%   directed(Class,S,T,t)    the beat at t is an actor-on-actor act.
%%   resourceOf(V, A)         numeric variable V is agent A's OWN
%%                            resource; the causal chain uses it to
%%                            reject self-inflicted numeric grounding.
%%
#defined tie/3.
#defined directed/4.
#defined capacity/3.
#defined stanceAt/4.
#defined pressureStanding/3.
#defined resourceOf/2.

%% Optional structure:
%%
%%   driftRate(K, M)    the record's own churn: K net ladder shifts per
%%                      M counted pair-periods. Bounds a story's net
%%                      drift (drift_glut). Declare at most ONE row --
%%                      each row grounds its own drift_glut charge.
%%
#defined driftRate/2.

%% Template fills -- content menus for the charge templates:
%%
%%   gateWeight(Class, W)   which sign-neg classes the conciliation
%%                          gate prices, and at what weight. A neg
%%                          class with no gateWeight is never gated.
%%   driven(S, T, t)        the domain found a reason for the
%%                          conciliatory beat at t on (S,T). Silences
%%                          the gate. (The driver-bus layer, when
%%                          re-admitted, derives it too.)
%%   sustainedClass(C)      genuinely repeatable classes: exempt from
%%                          stutter and retold.
%%   symmetricClass(C)      classes whose telling is direction-blind:
%%                          retold catches the argument-swapped rerun.
%%   brokerSymClass(C)      3-actor broker classes (arguments broker,
%%                          side, side): the mediated pair swaps the
%%                          same way under the same broker.
%%   rarity(Class, W)       base-rate rarity of a class. Unlisted
%%                          classes pay the engine's default.
%%   rarityOn(Class,A,B,W)  the same base rate priced ON THE PAIR.
%%                          Where defined it OVERRIDES rarity/2 for
%%                          any beat whose LEADING arguments are (A,B).
%%   chainEdge(TT, t)       the narrative ledger: the beat at t answers
%%                          the told beat at TT < t. Open bus: chain.lp
%%                          adds mechanical edges (supports); the topic
%%                          adds narrative ones. Read by diachronic
%%                          consistency and strict relevance.
%%
#defined gateWeight/2.
#defined driven/3.
#defined sustainedClass/1.
#defined symmetricClass/1.
#defined brokerSymClass/1.
#defined rarity/2.
#defined rarityOn/4.
#defined chainEdge/2.

%% The packs -- optional engine layers a domain switches on by
%% declaring the fact. Off, each pack grounds to nothing:
%%
%%   enable(drivers)     the generic conciliation-driver menu
%%                       (drivers.lp): told_pressure, own_campaign,
%%                       under_pressure, bond, reciprocity, mutual_hurt,
%%                       told_losses, strain, common_foe, encircled,
%%                       second_front, thread, brokered_channel -- every
%%                       driver expressible in interface vocabulary,
%%                       each feeding driven/3, the drivenBy ledger and
%%                       the causal chain at once.
%%
#defined enable/1.

%% The driver bus -- motivation with provenance, one write:
%%
%%   driver(S, T, Reason, Cites, t)
%%     The beat at t on (S,T) has a reason. Cites is the told beat the
%%     reason leans on (an earlier timestep), or `none` for a reason
%%     read off standing state. From one driver/5 atom the engine
%%     derives all three of what v1 topics wrote separately: driven/3
%%     (silencing the conciliation gate), drivenBy/2 (the shown
%%     ledger), and -- when Cites is a timestep -- chainEdge/2 (the
%%     narrative edge into the causal chain). The separate predicates
%%     remain open for direct writes.
%%
%%   drivenBy(t, Reason)
%%     The shown ledger: why the beat at t happened. Engine-derived
%%     from the bus; topics may also write it directly.
%%
#defined driver/5.
#defined drivenBy/2.

%% Realism budgets -- the engine owns the one budget constraint; the
%% domain declares the pools and their caps:
%%
%%   inPool(Family, Pool)   family -> budget pool. Engine families to
%%                          place: contact, pacing, repetition,
%%                          motivation, selfinterest, novelty --
%%                          plus continuity when `-c connected=0`
%%                          (consistency.lp's budgeted regime), plus
%%                          knowledge when perception instruments are
%%                          declared (perception.lp), plus
%%                          any family the domain derives itself.
%%                          budget.lp's canary (unpooledFamily/1)
%%                          names any family that fired outside every
%%                          pool.
%%   poolCap(Pool, B, t)    the pool's cap when the story is judged at
%%                          horizon t (declare inside #program
%%                          check(t); caps may scale with t).
%%
#defined inPool/2.
#defined poolCap/3.

%% The charge bus: many writers, one reader. WRITTEN by plausibility.lp and
%% the topic (more writers return with their layers); READ only by
%% budget.lp. Its single declaration lives here, on the seam, not in
%% any writer.
#defined implausibility/4.

%% ========================================================================
%% ENGINE -> TOPIC (read-backs) -- the vocabulary the engine derives
%% for the topic's own rules to read. Declared #defined so a topic
%% written against a subset of the engine stays quiet rather than
%% failing to ground.
%%
%%   reification.lp -- the occurs/2 and holds/3 vocabulary:
%%     holds1(N,A,t)        a unary boolean fluent, by name
%%     holds2(N,A,B,t)      a dyadic boolean fluent, by name
%%     event1(N,A,t)        a 1-arg beat, name + actor
%%     event2(N,A,B,t)      a 2-arg beat
%%     event3(N,A,B,C,t)    a 3-arg beat
%%     event4(N,A,B,C,D,t)  a 4-arg beat
%%     told(N,A,B,t)        any beat of 2+ arguments, keyed on its
%%                          first two -- the principals' normal form
%%     eventName(N,t)       the beat's class name
%%     involved(A,t)        A stood anywhere in the beat at t
%%     actor(A,t)           the beat's initiator (first-parameter
%%                          convention)
%%
%%   scenario-core.lp -- the story's pulse:
%%     acted(t)             a beat was told at step t
%%     stopped(t)           ...no beat was (silence, absorbing)
%%
%%   world.lp -- shared shapes:
%%     interacted(S,T,t)    S and T both stood in the beat at t
%%     coerciveBeat(S,T,t)  a serious coercive move by S on T at t
%%     warmBeat(S,T,t)      a sign-neg (conciliatory) move
%%     pairCalm(S,T,t)      the pair made peace on stage at t
%%     quarrelClosed(A,B,TT,t) the pressure told at TT has since settled
%%     brokered(M,S,T,TT)   M mediated the (S,T) pair at TT
%%     affiliativeStake(S,T) S plays for good relations with T
%%     adversarialStake(S,T) S has a reason to coerce T
%%
%%   plausibility.lp -- one family predicate a topic drives on:
%%     motiveDriven(t)      the beat at t was not priced by the
%%                          motivation family (a driver candidate)
%%
%%   chain.lp -- the causal chain's read-backs:
%%     supports(TT,t)       the beat at t reads a standing mark the
%%                          beat at TT left (the mechanical edge)
%%     grounded(t)          the beat at t is supported by SOME edge
%%
%%   environment.lp -- the world's motion, distinguished:
%%     happened(E,t)        scheduled exogenous event E fired at t
%%     worldMoved(V,t)        V changed at t by dynamics, not by the
%%                          beat -- read by beatMoved, own_goal and
%%                          the relevance floor to subtract the
%%                          world's motion from the story's
%%
#defined happened/2.      % environment.lp
#defined worldMoved/2.      % environment.lp
#defined misperception/4. % perception.lp
#defined surprised/2.     % perception.lp
#defined covertNow/1.     % perception.lp: the beat at t is covert --
                          % exempt it from answerability expectations
                          % (a move the target never saw owes no answer)
#defined believedHolds2/5. % perception.lp: dyadic fluent F(X,Y) as
                          % actor A believes it at t -- truth overlaid
                          % with A's misperceptions. The hook a topic's
                          % own drivers adopt to become belief-aware.
#defined interacted/3.    % world.lp
#defined coerciveBeat/3.  % world.lp
#defined warmBeat/3.      % world.lp
#defined pairCalm/3.      % world.lp
#defined quarrelClosed/4. % world.lp
#defined brokered/4.      % world.lp
#defined affiliativeStake/2. % world.lp
#defined adversarialStake/2. % world.lp
#defined motiveDriven/1.  % plausibility.lp
#defined supports/2.      % chain.lp
#defined grounded/1.      % chain.lp
#defined holds1/3.        % reification.lp
#defined holds2/4.        % reification.lp
#defined event1/3.        % reification.lp
#defined event2/4.        % reification.lp
#defined event3/5.        % reification.lp
#defined event4/6.        % reification.lp
#defined told/4.          % reification.lp
#defined eventName/2.     % reification.lp
#defined involved/2.      % reification.lp
#defined actor/2.         % reification.lp


%% ------- polyscene/perception.lp -------
%% perception.lp -- actors' beliefs, as a sparse divergence ledger
%% (v4, NEW).
%%
%% Until this layer every actor was omniscient: whatever stood in the
%% world, every actor could act on. But scenario work is, in Wack's
%% words, "the gentle art of reperceiving" -- what matters is the gap
%% between the world and the decision-maker's MENTAL MODEL of it (van
%% der Heijden); the IR literature calls the gap MISPERCEPTION
%% (Jervis), war-gaming calls the mechanics hidden information. This
%% module models exactly the gap, nothing else:
%%
%%   IN A TOLD SCENARIO, SEEING IS BELIEVING. Public beats are common
%%   knowledge; belief equals truth BY DEFAULT. The engine represents
%%   only the DIVERGENCES:
%%
%%     misperception(A, V, B, t)   actor A believes boolean V has
%%                                 value B, and is wrong.
%%
%% Misperceptions are BORN two ways:
%%   1. declared -- the analyst's instrument, believes(A, V, B): where
%%      it diverges from the initial state, the misperception stands
%%      from the open ("Russia believes the alliance will not
%%      respond"). Loud on a mis-spelled actor or variable.
%%   2. covert change -- the topic's table, covertClass(C): when a
%%      C-class beat flips V, actors who did not SEE the beat keep
%%      believing the old value. Default sight is the beat's
%%      INITIATOR only (fog of war: even the target may not know);
%%      sees/2 is an open bus the topic widens (detection,
%%      intelligence-sharing).
%%
%% ...and DIE by observation: a public change is common knowledge; a
%% witnessed covert change informs the witness; and contact with
%% reality corrects -- an actor whose own beat reads V learns V (and
%% is charged once, below). The correction moment is a first-class
%% read-back:
%%
%%     surprised(A, t)   the beat where A's world-model broke --
%%                       Wack's surprise, machine-marked.
%%
%% A misperception that a later change makes ACCIDENTALLY RIGHT dies
%% silently: the actor was never informed, merely lucky, and no
%% surprise is marked.
%%
%% One charge, one new family: acting on what you could not know.
%%
%%     implausibility(knowledge, unknowable(N,S), t, w_unknowable)
%%       the beat's precondition holds in truth, but its actor
%%       believes otherwise about a variable it reads. A charge, not
%%       a hard constraint -- a misperceiving actor CAN stumble into
%%       the right move; it is implausible, not impossible. The
%%       generative effect: the solver steers misperceiving actors
%%       into beats CONSISTENT with their false beliefs -- declare
%%       the blind spot and the actor behaves believably wrong.
%%
%% Grounding stays sparse: the ledger materializes only for variables
%% that CAN diverge -- those named in believes/3 rows plus those a
%% covert class can write.
%%
%% ROUND-1 LIMITS, deliberate: booleans only (numeric under- and
%% over-estimates need interval machinery); no nested beliefs ("A
%% believes B believes..."); no deception classes (beats that PLANT
%% false beliefs); the driver menu still reads the true world. Each
%% would build on this ledger.
%%
%% Reads task facts (action/1, postcondition/4, precondition/3,
%% variable/1, numVariable/1), planner state (holds/3, caused/3,
%% occurs/2), reification (eventName, actor -- and @base from
%% runtime.lp), the interface (agent, covertClass, believes) and
%% environment.lp's worldMoved (exogenous change is PUBLIC: the
%% contextual environment is common knowledge). Depends on tuning.lp
%% (w_unknowable).

#defined believes/3.      % interface: the analyst's instrument
#defined covertClass/1.   % interface: the topic's hidden classes
#defined postcondition/4. % the compiled task's effect table
#defined precondition/3.
#defined numVariable/1.
#defined worldMoved/2.    % environment.lp

%% ========================================================================
#program base.

% well-formedness, loud: a belief must name a principal and a compiled
% boolean variable
:- believes(A,_,_), not agent(A).
:- believes(_,V,_), not variable(V).
:- believes(_,V,_), numVariable(V).
:- believes(_,_,B), B != true, B != false.

% the watched set (sparse): declared divergences, plus every boolean a
% covert class can write (@base folds compiled variant suffixes)
beliefWatched(V) :- believes(_,V,_).
covertAction(action((N,A1)))           :- action(action((N,A1))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2)))        :- action(action((N,A1,A2))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3)))     :- action(action((N,A1,A2,A3))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3,A4)))  :- action(action((N,A1,A2,A3,A4))),
                                          C = @base(N), covertClass(C).
beliefWatched(V) :- covertAction(A), postcondition(A,_,V,_),
                    not numVariable(V).

% SELF-KNOWLEDGE (round 2): an agent always perceives the variables
% it OWNS -- the FIRST-argument position, the codebase's
% first-parameter convention (a stance fluent (F,S,T) is S's stance).
% You know your own posture; you misperceive OTHERS' (Jervis) -- and
% deliberately NOT the second position: covert hostility TOWARD you
% is exactly what you miss (covert operations work because standing
% in the target seat grants no sight), and covertly planted unrest
% in your streets (discontent(pop, country)) is missed by the
% country until it manifests publicly. Governs the spontaneous
% (covert-spawn) channel only: the analyst may still DECLARE denial
% (believes/3 about an owned variable is honored -- leaders in
% denial are an instrument, not an accident).
selfFacing(A, variable((F,A)))   :- beliefWatched(variable((F,A))),   agent(A).
selfFacing(A, variable((F,A,B))) :- beliefWatched(variable((F,A,B))), agent(A).

% the declared divergence, standing from the open
misperception(A,V,true,0)  :- believes(A,V,true),  agent(A),
                              not holds(V, value(V,true), 0).
misperception(A,V,false,0) :- believes(A,V,false), agent(A),
                              holds(V, value(V,true), 0).

%% ---- the believed world (round 2) ---------------------------------------
% believedHolds2(A,F,X,Y,t): dyadic fluent F(X,Y) is true AS A
% BELIEVES IT -- the truth, overridden by A's standing misperception.
% With no misperception anywhere this is bit-identical to holds2, so
% a run with no perception data changes nothing downstream. The
% belief-aware driver menu reads it (drivers.lp), and it is a
% read-back on the seam so a topic's own drivers can adopt it too.
believedHolds2(A,F,X,Y,0) :- holds2(F,X,Y,0), agent(A),
                             not misperception(A, variable((F,X,Y)), false, 0).
believedHolds2(A,F,X,Y,0) :- misperception(A, variable((F,X,Y)), true, 0).

%% ========================================================================
#program step(t).

% default sight: the beat's initiator; the bus is open for the topic
% (detection rules, intelligence-sharing, briefed allies)
sees(A,t) :- actor(A,t).

% the believed world at each state (see the base block)
believedHolds2(A,F,X,Y,t) :- holds2(F,X,Y,t), agent(A),
                             not misperception(A, variable((F,X,Y)), false, t).
believedHolds2(A,F,X,Y,t) :- misperception(A, variable((F,X,Y)), true, t).

% a watched boolean actually changing at t, split covert / public
% (exogenous change is public: everyone reads the contextual
% environment)
flipped(V,t)    :- beliefWatched(V), caused(V,Val,t), not holds(V,Val,t-1).
covertNow(t)    :- eventName(N,t), covertClass(N).
covertFlip(V,t) :- flipped(V,t), covertNow(t), not worldMoved(V,t).
publicFlip(V,t) :- flipped(V,t), not covertFlip(V,t).

% what A believed coming into the step: its standing misperception,
% else the truth as it stood
priorBelief(A,V,B,t)     :- misperception(A,V,B,t-1).
priorBelief(A,V,true,t)  :- beliefWatched(V), agent(A),
                            holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).
priorBelief(A,V,false,t) :- beliefWatched(V), agent(A),
                            not holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).

% wrongness against the truth at t
wrongAt(V,true,t)  :- beliefWatched(V), not holds(V, value(V,true), t).
wrongAt(V,false,t) :- beliefWatched(V), holds(V, value(V,true), t).

% BORN: an unseen covert change strands A on the old value -- unless
% the variable is A's own state (self-knowledge)...
misperception(A,V,B,t) :- covertFlip(V,t), agent(A), not sees(A,t),
                          priorBelief(A,V,B,t), wrongAt(V,B,t),
                          not selfFacing(A,V).
% ...and INERTIA: a standing misperception persists while wrong and
% uncorrected (a change that makes it accidentally right ends it
% silently -- lucky is not informed)
misperception(A,V,B,t) :- misperception(A,V,B,t-1), wrongAt(V,B,t),
                          not corrected(A,V,t).

% DIES by observation: a public change is common knowledge; a
% witnessed covert change informs the witness; contact with reality
% corrects (the actor's own beat reads V)
corrected(A,V,t) :- publicFlip(V,t), agent(A).
corrected(A,V,t) :- covertFlip(V,t), sees(A,t).
corrected(A,V,t) :- actor(A,t), occurs(Act,t), precondition(Act,V,_).

% the surprise: the beat where A's world-model broke
surprised(A,t) :- misperception(A,V,_,t-1), corrected(A,V,t).

% the knowledge charge: the beat's precondition holds in truth, but
% its actor believed otherwise about a variable it reads. Several
% misread variables in one beat merge into the beat's one charge.
implausibility(knowledge, unknowable(N,S), t, w_unknowable) :-
    occurs(Act,t), actor(S,t), eventName(N,t),
    precondition(Act,V,_), misperception(S,V,_,t-1).

% covertNow/1 is a read-back (declared in interface.lp): topics use it
% to exempt covert beats from answerability expectations -- a move the
% target never saw owes no answer
#show surprised/2.
#show misperception/4.


%% ------- polyscene/plausibility.lp -------
%% plausibility.lp -- the generic implausibility families (v4).
%%
%% THE PLAUSIBILITY GATE'S CHARGE SIDE. The planner guarantees only
%% causal POSSIBILITY (every beat executes); the scenario planning
%% literature's plausibility bar -- would an informed audience accept
%% this could happen? -- is higher, and this file is its model: every
%% dramaturgical "that would not happen" charge, by family:
%%
%%   contact      bolt            a serious move between strangers
%%   pacing       ladder_jump     a top-rung move with no prelude
%%                bad_faith       stance down-and-back-up in a window
%%                see_saw         a pair's stance reversing twice
%%                drift_glut      net drift beyond the record's churn
%%   repetition   stutter/retold  reruns read staged
%%   motivation   thaw_from_nowhere   conciliation with no driver
%%   selfinterest kick_when_down  a grave move on a ruined target
%%                own_goal        moving the world against your stake
%%   novelty      base_rate/unlisted   how rare is this class?
%%
%% Each charge is a reified implausibility/4 tuple on the shared bus
%% that budget.lp reads: realism is a GATE, not a score -- the charges
%% price a telling, the pool caps admit or refuse it, and no
%% probability is attached to anything. Per-beat charges live in
%% step(t) and are NOT query-gated; whole-story charges (drift_glut,
%% see_saw) live in check(t) and ARE query-gated. Reads the interface,
%% world and reification; depends on tuning.lp for every weight and
%% threshold.

%% ========================================================================
#program base.

% the rarity table's coverage (novelty family)
rarityListed(N) :- rarity(N,_).

%% ========================================================================
#program step(t).

% --- contact: no bolts from the blue --------------------------------------
implausibility(contact, bolt(C,S,T), t, w_bolt) :-
    directed(C,S,T,t), actionSign(C,pos), actionIntensity(C,L), L >= 1,
    not tie(S,T,t-1), not recentlyInteracted(S,T,t).

% --- pacing: escalation moves like a ladder --------------------------------
% a top-rung move with no prelude: no earlier serious beat on the
% pair and no standing pressure
prelude(S,T,t) :- coerciveBeat(S,T,TT), TT < t.
prelude(S,T,t) :- pressureStanding(S,T,t-1).
implausibility(pacing, ladder_jump(C,S,T), t, w_ladder_jump) :-
    directed(C,S,T,t), actionIntensity(C,M), maxIntensity(M),
    not prelude(S,T,t).

% the class-blind wiggle: the stance stepped down and back up on the
% same pair within the window, via quiet moves (loud re-escalations
% are the domain's flip-flop machinery's business)
loudBeat(S,T,t) :- coerciveBeat(S,T,t).
loudBeat(S,T,t) :- coerciveBeat(T,S,t).
implausibility(pacing, bad_faith(S,T), t, w_bad_faith) :-
    shiftN(S,T,t,up), shiftN(S,T,TT,down), TT >= t-bad_faith_window, TT < t,
    not loudBeat(S,T,t).

% --- repetition: dramaturgy -----------------------------------------------
% the same action twice in a row
repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(repetition, stutter(N), t, w_stutter) :-
    repeatedAction(t), eventName(N,t), not sustainedClass(N).

% retelling: the same event class on the same principals anywhere in
% the telling reads staged. told/4 is the principals' normal form
% (reification.lp), so one rule covers arities 2..4...
implausibility(repetition, retold(N,A), t, w_retold) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,A,B,TT), TT < t, not sustainedClass(N).

% ...and direction-blind for the classes whose telling is symmetric:
% the argument-swapped rerun is the same beat
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    told(N,A,B,t), told(N,B,A,TT), TT < t, symmetricClass(N).
% the brokered pair swaps the same way under the same broker
implausibility(repetition, retold(N,M,S,T), t, w_retold) :-
    event3(N,M,S,T,t), event3(N,M,T,S,TT), TT < t, brokerSymClass(N).

% --- motivation: conciliation needs a reason -------------------------------
% the gate: a sign-neg act the domain prices (gateWeight) pays unless
% a driver was found (driven/3 -- topic-supplied until the driver
% layers return). WHY a beat is driven is the drivenBy ledger.
implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).

% a beat this family did not price is motive-driven: motivation
% propagates along the chain, and it looks strictly backwards, so the
% recursion through negation is stratified by time
motiveDriven(t) :- acted(t), not motivePriced(t).
motivePriced(t) :- implausibility(motivation,_,t,_).

% --- selfinterest: actors act in their own interest ------------------------
implausibility(selfinterest, kick_when_down(C,S,T), t, w_kick) :-
    directed(C,S,T,t), actionIntensity(C,L), L >= grave_intensity,
    capacity(T,X,t-1), X <= capacity_floor.

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat -- charge whoever moves the world against
% their own stake, proportional to the stake and never free: the
% ceiling division prices the smallest stake at 1, where a floor
% would emit weight-0 charges (ledger noise, and a stake sold off
% for nothing)
% (an exogenous flip is the world's doing, not the beat's actor's --
% worldMoved exempts it, or the actor on stage would answer for drift)
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t),
    not worldMoved(V,t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t),
    not worldMoved(V,t).
implausibility(selfinterest, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W),
    WW = (|W|+stake_unit-1)/stake_unit.

% --- novelty: how rare is this kind of event? ------------------------------
% Two prices, and the SPECIFIC one wins. A topic that can say how rare a
% class is ON THIS PAIR supplies rarityOn/4, and a beat whose first two
% arguments are its acting pair is charged at that pair's own base rate
% instead of the class-wide one. The pair is read off the beat through
% told/4, reification's principals' normal form. A class whose leading
% arguments are NOT an acting pair simply gets no rarityOn/4 fact and
% falls back; so does every topic that never defines rarityOn/4 at all.
dyadPriced(N,t) :- eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,_).

implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), told(N,A,B,t), rarityOn(N,A,B,W).
implausibility(novelty, base_rate(N), t, W) :-
    eventName(N,t), rarity(N,W), not dyadPriced(N,t).
implausibility(novelty, unlisted(N),  t, w_unlisted) :-
    eventName(N,t), not rarityListed(N), not dyadPriced(N,t).

%% ========================================================================
#program check(t).

% --- pacing, judged whole -------------------------------------------------
% net drift: a story may drift, net, only about as far as the record's
% own churn admits. The TALLY is the normalized shifts (shiftN: one
% count per world-shift, whichever direction the domain stores the
% stance fluent in); the ALLOWANCE is calibrated in ORDERED-pair
% instances -- pairCount ranges over ordered pairs, and driftRate's
% pair-periods are counted the same way -- so the tally is doubled
% (2*N) to meet it in the same unit.
pairCount(P) :- query(t), P = #count{ S,T : agent(S), agent(T), S != T }.
downshiftCount(D) :- query(t), D = #count{ S,T,TT : shiftN(S,T,TT,down) }.
upshiftCount(U)   :- query(t), U = #count{ S,T,TT : shiftN(S,T,TT,up) }.
implausibility(pacing, drift_glut, t, (2*N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, 2*N > A.

% the see-saw, spacing-immune: one direction reversal is a story arc;
% every further reversal on the same pair pays wherever it lands
shiftBetween(S,T,T1,T2) :- shiftN(S,T,T1,_), shiftN(S,T,T2,_),
                           shiftN(S,T,TM,_), T1 < TM, TM < T2.
reversal(S,T,T2) :- shiftN(S,T,T1,D1), shiftN(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(pacing, see_saw(S,T), TT, w_see_saw) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.


%% ------- polyscene/reification.lp -------
%% reification.lp -- pure vocabulary: occurs/2 and holds/3 unpacked (v4).
%%
%% Derives no charge and no objective. It turns the planner's occurs/2
%% into name+arguments (event1..event4, eventName, involved, actor) and
%% the planner's holds/3 into boolean fluents by name (holds1/holds2).
%% Its one constraint is the arity canary at the bottom: a beat this
%% schema cannot unpack must fail loudly, not escape judgment. This is
%% what a topic file depends on most heavily, so it is a base module
%% every subset keeps.
%%
%% told/4 is the principals' normal form -- any beat of two or more
%% arguments keyed on its first two -- so a topic can key its own
%% dramaturgy on one predicate instead of three.
%%
%% Reads planner predicates (occurs/2, holds/3) only. @base/1 (from
%% runtime.lp) is called here, so runtime.lp is required whenever this
%% module is loaded.

%% ========================================================================
#program base.

holds1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
holds2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).

%% ========================================================================
#program step(t).

% occurs/2 unpacked by arity into name + args (@base strips the
% compiled _N variant suffixes)
event1(@base(N),A,t)       :- occurs(action((N,A)), t).
event2(@base(N),A,B,t)     :- occurs(action((N,A,B)), t).
event3(@base(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
event4(@base(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

eventName(N,t) :- event1(N,_,t).
eventName(N,t) :- event2(N,_,_,t).
eventName(N,t) :- event3(N,_,_,_,t).
eventName(N,t) :- event4(N,_,_,_,_,t).

% the principals' normal form: any beat of 2+ arguments, keyed on its
% first two (the (actor, counterpart) convention). told/4 deliberately
% forgets the arity: PDDL action names are unique per domain, so two
% told atoms with the same name always came from the same schema and
% no cross-arity join can arise
told(N,A,B,t) :- event2(N,A,B,t).
told(N,A,B,t) :- event3(N,A,B,_,t).
told(N,A,B,t) :- event4(N,A,B,_,_,t).

involved(A,t) :- event1(_,A,t).
involved(A,t) :- event2(_,A,_,t).     involved(B,t) :- event2(_,_,B,t).
involved(A,t) :- event3(_,A,_,_,t).   involved(B,t) :- event3(_,_,B,_,t).
involved(C,t) :- event3(_,_,_,C,t).
involved(A,t) :- event4(_,A,_,_,_,t). involved(B,t) :- event4(_,_,B,_,_,t).
involved(C,t) :- event4(_,_,_,C,_,t). involved(D,t) :- event4(_,_,_,_,D,t).

% the initiator of each beat, by the first-parameter convention
actor(A,t) :- event1(_,A,t).       actor(A,t) :- event2(_,A,_,t).
actor(A,t) :- event3(_,A,_,_,t).   actor(A,t) :- event4(_,A,_,_,_,t).

holds1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
holds2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).

% the arity canary: an action outside the event1..event4 schema (a
% nullary action, or one of five or more arguments) reifies to nothing
% -- no eventName, no actor, no involved -- and would silently escape
% every family's judgment. The engine refuses to tell what it cannot
% see; widen the schema before widening a domain past arity 4
:- occurs(_,t), not eventName(_,t).


%% ------- polyscene/relevance.lp -------
%% relevance.lp -- relevance to the focal question (v4, NEW).
%%
%% The scenario literature's third quality requirement. Scenario work
%% STARTS with a focal issue or decision (Schwartz's step one; CSF's
%% focal question), and a scenario is valid only if it speaks to it
%% (Wilson's relevance criterion). Nothing in the kernel represents
%% the focal question, so a telling about entirely peripheral matters
%% satisfies every other constraint. This layer models the question
%% as DATA:
%%
%%   focal(V)   a compiled variable the focal question is about --
%%                boolean or numeric, in the compiled spelling. Their
%%                natural channel is the facts side of a run
%%                (Topic.facts(), task.extra_facts); a topic may ship
%%                standing ones. Inert when absent; a focal declaration naming
%%                no compiled variable is UNSAT, the loud failure.
%%
%% Two grades of requirement:
%%
%%   THE FLOOR (always on when any focal variable is declared): the story
%%   bears on the question -- at least one beat writes some focal variable
%%   variable. Deliberately weaker than "the closing state differs":
%%   a story where the feared thing rises and then subsides is highly
%%   relevant despite closing where it opened.
%%
%%   THE STRICT FORM (-c relevance_strict=1): every beat earns its
%%   telling -- every told beat lies in the backward closure over
%%   chainEdge from the focal-writing beats. No irrelevant
%%   subplots: the whole story is causally rooted in the focal
%%   question. This is the signpost computation of v3's foresight
%%   with the roles reversed -- there the closure was a read-out
%%   ("watch these beats"), here membership is mandatory. Off by
%%   default because it inherits the chain's known blind spots (see
%%   chain.lp's numeric-sum seam): a genuinely relevant beat the
%%   chain cannot see would be over-rejected.
%%
%% What this layer deliberately does NOT do: model relevance through
%% objectives. An optimizer preference can make tellings MORE relevant
%% but cannot guarantee anything -- with no admissible relevant story
%% it happily returns an irrelevant one. The requirement is a
%% constraint; the "prefer the most relevant" layers (stakes, depth)
%% return later, above it.
%%
%% Reads planner facts (variable/1), chain.lp (written, wroteNumeric,
%% chainEdge -- all #defined, so a subset load without chain.lp
%% leaves only the floor's boolean half... see below) and core
%% (acted). Depends on tuning.lp (relevance_strict).

#defined written/2.       % chain.lp
#defined wroteNumeric/2.  % chain.lp
#defined chainEdge/2.     % chain.lp + the topic's narrative edges

%% ========================================================================
#program base.

% well-formedness: a focal declaration must name a compiled variable
:- focal(V), not variable(V).

someFocal :- focal(_).

%% ========================================================================
#program check(t).

% the beats that write what the question is about. An EXOGENOUS write
% is excluded: the floor asks whether the STORY bears on the question,
% and a number drifting with no beat about it is a world with no story
focalWrite(TT) :- query(t), focal(V), written(V,TT),
                    not worldMoved(V,TT).
focalWrite(TT) :- query(t), focal(V), wroteNumeric(V,TT),
                    not worldMoved(V,TT).

% --- the floor: the story bears on the question --------------------------
focalMoved :- focalWrite(_).
:- query(t), someFocal, not focalMoved.

% --- the strict form: every beat earns its telling -----------------------
% the closure, backwards over the chain's open edge bus: a beat is
% relevant when it writes a focal variable or when a relevant beat leans on
% it, however indirectly
relevant(TT) :- focalWrite(TT).
relevant(TT) :- relevant(T2), chainEdge(TT,T2), TT < T2.
:- relevance_strict = 1, query(t), someFocal, acted(TT), not relevant(TT).


%% ------- polyscene/runtime.lp -------
%% runtime.lp -- the engine's one and only #script (python) block (v4).
%%
%% Split out because clingo script blocks share a single namespace and
%% execute in load order: a second definition of main/1 (or of @base,
%% @q, @pddl) would silently shadow the first. Keeping exactly one
%% script block in the whole program removes that hazard.
%%
%% This file is MANDATORY, not optional: @base/1 is called during
%% grounding of the reification rules (event1(@base(N),A,t) :- ...), so
%% the program will not ground without it. @q and @pddl are the topic's
%% spelling bridges to the driver. main/1 is the standalone CLI entry
%% (`clingo <dump>.lp`); the multi-shot driver does its own grounding
%% and never calls it.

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
    go out through @pddl, so the driver reads them verbatim."""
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


%% ------- polyscene/scenario-core.lp -------
%% scenario-core.lp -- the irreducible core of the scenario machine (v4).
%%
%% Every constraint here is a HARD requirement: a telling that violates
%% one is not a scenario at all, regardless of which judgment layers
%% are loaded on top. The requirements:
%%
%%   1. a complete initial state (closed-world completion of the
%%      compiled inits, so preconditions can read explicit falsity);
%%   2. pacing: at most one beat per step -- this CHOICE rule replaces
%%      the planner's exactly-one rule (the driver strips that rule
%%      expecting the pacing choice to live here);
%%   3. no vacuous beats: a beat must move the world;
%%   4. one telling, not fragments: silence is absorbing -- once the
%%      story stops, it stays stopped;
%%   5. a minimum length (min_len, capped by the queried horizon);
%%   6. the fence: the telling ends at the queried horizon, so no beat
%%      escapes judgment;
%%   7. the declared numeric scale: constant-delta effects saturate at
%%      the topic's numBound/3 instead of running off the scale (this
%%      restates the second planner rule the driver strips).
%%
%% Reads only planner predicates (holds/3, caused/3, occurs/2) and task
%% facts (variable/1, initialState/2, numVariable/1, numEffect/3,
%% numAssign/3) plus the interface's numBound/3. Depends on tuning.lp
%% (min_len).

% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.
#defined worldMoved/2.      % environment.lp; absent, nothing is exempted

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

#show occurs/2.

% the declared numeric scale (see the step rules below)
bounded(V) :- numBound(V, _, _).

% a scale must be a scale: one interval per variable, low end first
:- numBound(V, LB, UB), LB > UB.
:- numBound(V, LB, UB), numBound(V, LB2, UB2), (LB, UB) != (LB2, UB2).

%% ========================================================================
#program step(t).

% one beat per step at most; the driver strips the base encoding's
% exactly-one rule expecting the pacing choice to live here
{occurs(Action, t) : action(Action)} 1.
acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% no vacuous steps: a beat must move the world -- some fluent flips or
% a number moves; without this a beat can retell a standing fact as
% news. A nonzero delta counts as movement only on an UNBOUNDED
% variable: on a declared scale the delta saturates, so a beat pounding
% a number already at its bound moved nothing -- there the first clause
% judges it, by whether the caused value was already standing. An
% EXOGENOUS write (environment.lp) is the world's motion, not the
% beat's: a beat cannot hide its vacuity behind a drift tick that
% happens to share its step.
beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1), not worldMoved(V,t).
beatMoved(t) :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

% story shape: silence is absorbing
:- acted(t), stopped(t-1), t > 1.

% --- the numeric scale ---------------------------------------------------
% The planner applies a constant numeric delta unboundedly; the driver
% strips that rule (the same seam that swaps the exactly-one action
% rule for the pacing choice) and this block re-states it: verbatim
% for a variable with no declared scale, SATURATING where the topic
% states numBound/3. Declaring a bound is a SEMANTIC claim -- an
% economy measured 0..9 stays 0..9, a further blow at the floor is
% absorbed -- and it also collapses the grounder's value range for V
% from O(horizon) to the scale's width. Constant-delta effects
% (numEffect/3) only: numAssign/3 is already O(1) for the grounder,
% and the expression forms keep the planner's own rules.

% the planner's own rule, restated for the undeclared variables
caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 not bounded(V).

% the declared ones saturate: in range the delta applies, past an end
% it lands on the end
caused(V, value(V, X + D), t) :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, UB),
                                 X + D >= LB, X + D <= UB.
caused(V, value(V, LB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, LB, _), X + D < LB.
caused(V, value(V, UB), t)    :- occurs(A, t), numEffect(A, V, D),
                                 holds(V, value(V, X), t - 1),
                                 numBound(V, _, UB), X + D > UB.

%% ========================================================================
#program check(t).

% minimum length, capped by the queried horizon: a telling runs at
% least min_len beats -- or fills the whole window when the window
% itself is shorter. Without the cap a horizon below min_len asks for
% a beat at a step that was never grounded and is silently UNSAT
:- query(t), t >= min_len, not acted(min_len).
:- query(t), t <  min_len, not acted(t).

% the telling ends at the QUERIED horizon: the story is judged at
% whichever horizon query/1 raises, and a beat past it would escape
% every family's check(t) judgment
:- query(t), occurs(_,TT), TT > t.


%% ------- polyscene/strategy.lp -------
%% strategy.lp -- the strategy under test: wind-tunnelling, from
%% scripted moves to standing policies (v4, NEW).
%%
%% The scenario literature wind-tunnels a strategy by exploring it
%% "within a fictional scenario game" (CSF): pin what the strategy
%% commits to, bar what it forswears, then generate -- the futures
%% that come back are the tunnel. v3 had the SCRIPTED half; this
%% module restores it under plain names and adds the half war-gaming
%% actually needs: a strategy is not a fixed move list but a STANDING
%% POLICY -- a conditional commitment ("if X mobilizes, sanction
%% within two beats"). Deterrence doctrine gives the vocabulary: a
%% RED LINE, and the RESPONSE its crossing demands.
%%
%% All instruments are per-run analyst facts, inert when absent, and
%% CONSTRAINTS: a strategy the world cannot execute is UNSAT -- the
%% strategy does not survive contact, which is what the tunnel is
%% for. Two policy halves that do not name each other are a loud
%% authoring error.
%%
%% The scripted moves:
%%
%%   commit(A, TT)         the exact compiled action A is the beat at
%%                         TT -- A in occurs/2 spelling,
%%                         action((@q("class"), args...)).
%%   commitOn(C, S, T, TT) the class-level form: some C-class beat by
%%                         S on T at beat TT (told/4, the principals'
%%                         normal form).
%%   refrain(C)            the forsworn move: no C-class beat is told.
%%   refrainOn(C, S, T)    ...none by S on T.
%%   sitsOut(A)            the benched actor: A initiates no beat
%%                         (the withdrawal probe).
%%
%% The standing policy (NEW):
%%
%%   redLine(P, C, S, T)     policy P's trigger: a C-class beat by S
%%                           on T crosses the line.
%%   response(P, C, X, Y, K) crossing P demands a C-class beat by X
%%                           on Y within K beats of the crossing.
%%
%% Every telling in which the line is crossed must contain the
%% response inside the window -- HARD: a telling where the strategy
%% does not respond is not testing that strategy. A crossing so late
%% that its window runs past the horizon is unjudgeable and waived
%% (the same mercy the dangling charge shows the last beats). Each
%% crossing opens its own window; one response beat inside two
%% overlapping windows serves both. A policy conflicting with a
%% refrain -- or with the world -- is UNSAT: the strategy is
%% incoherent, and that verdict is the finding.
%%
%% Read-back: crossed(P, TT) -- which red lines this telling crossed,
%% and when. Shown, so the tunnel's report carries the triggers.
%%
%% Reads reification (told/4, eventName, actor) and the planner's
%% occurs/2. Needs no consts; windows arrive in the data.

%% ========================================================================
#program base.

% a policy must have both halves -- loud, not inert
:- redLine(P,_,_,_),    not policyResponds(P).
:- response(P,_,_,_,_), not policyTriggers(P).
policyResponds(P) :- response(P,_,_,_,_).
policyTriggers(P) :- redLine(P,_,_,_).

%% ========================================================================
#program check(t).

%% ---- the scripted moves -------------------------------------------------
:- query(t), commit(A,TT),        not occurs(A,TT).
:- query(t), commitOn(C,S,T,TT),  not told(C,S,T,TT).
:- query(t), refrain(C),          eventName(C,_).
:- query(t), refrainOn(C,S,T),    told(C,S,T,_).
:- query(t), sitsOut(A),          actor(A,_).

%% ---- the standing policy ------------------------------------------------
% the crossing: a red-line beat was told
crossed(P,TT) :- query(t), redLine(P,C,S,T), told(C,S,T,TT).

% the response arrived inside the crossing's window
respondedTo(P,TT) :- crossed(P,TT), response(P,C,X,Y,K),
                     told(C,X,Y,TR), TT < TR, TR <= TT+K.

% a judgeable crossing (window inside the horizon) must be answered
:- query(t), crossed(P,TT), response(P,_,_,_,K), TT + K <= t,
   not respondedTo(P,TT).

#show crossed/2.


%% ------- polyscene/tuning.lp -------
%% tuning.lp -- every #const the engine reads, and nothing else (v4).
%%
%% Split out because clingo rejects a #const declared in two files, and
%% this is the file a topic author overrides from the command line
%% (`clingo ... -c w_bolt=6`), so it is kept flat and unburied.
%% Constants are global to the whole program; a -c override on the
%% command line wins over the value here.
%%
%% The form of every threshold is generic; the right VALUE is the
%% domain's to tune. As further layers are re-added, their thresholds
%% and weights come home to this file.

%% ---- story thresholds (scenario-core.lp, world.lp) ----------------------
#const min_len          = 3.   % fewest told beats a story may have
                               % (capped by the queried horizon)
#const contact_window   = 3.   % pair-contact memory, in beats
#const serious_intensity = 2.  % "serious" coercion
#const grave_intensity  = 3.   % "grave": kicking a ruined target
#const capacity_floor   = 0.   % "ruined" means capacity at or below
#const stake_unit       = 5.   % own_goal charges |stake|/stake_unit,
                               % rounded UP (a lost stake is never free)
#const bad_faith_window = 3.   % beats within which down-then-up pays
#const hostile_rank     = 2.   % stance rung at/above which the pair's
                               % standing is itself foe-hood (drivers)
#const hurt_floor       = 3.   % capacity at/below = "hurting"
                               % (the mutual_hurt driver)
#const strain_floor     = 1.   % capacity at/below = "strained"
                               % (the strain driver)
#const strict_pools     = 0.   % 1: a family charged outside every
                               % declared budget pool is a hard error
                               % (budget.lp's canary; 0 = shown only)

%% ---- internal consistency and relevance (chain.lp, consistency.lp,
%% relevance.lp) -----------------------------------------------------------
#const chain_or         = 1.   % 1: a beat licensed through a
                               % disjunctive precondition grounds
                               % support edges from its holding
                               % disjuncts; 0: conjunctive-only chain
#const connected        = 1.   % diachronic consistency's regime:
                               % 1 = HARD, an ungrounded non-opening
                               % beat is not a scenario; 0 = the
                               % budgeted v3 `episodic` charge in the
                               % `continuity` family instead
#const w_loose_thread   = 4.   % the episodic charge's weight
                               % (connected=0 only)
#const relevance_strict = 0.   % 1: every told beat must lie in the
                               % backward chain-closure from the
                               % focal-writing beats (no irrelevant
                               % subplots); 0: the floor only

%% ---- charge weights (plausibility.lp) ----------------------------------------
#const w_bolt           = 8.
#const w_ladder_jump    = 5.
#const w_bad_faith      = 5.
#const w_see_saw        = 4.
#const w_stutter        = 2.
#const w_retold         = 4.
#const w_kick           = 5.
#const w_unlisted       = 3.   % a class the rarity table forgot

%% ---- the plausibility knobs (budget.lp) ---------------------------------
#const stress       = 100. % the plausibility leash, in percent:
                           % reads every declared poolCap as
                           % (B*stress)/100. 100 = the domain's budgets
                           % exactly; 0 = no pooled implausibility at
                           % all (the most conventional telling the
                           % world admits -- or UNSAT, itself a
                           % finding); 300 = triple leash, the
                           % wild-card sweep.
#const polish_sign  = 1.   % the ordinariness tiebreak's direction:
                           % 1 = among otherwise-tied tellings prefer
                           % the LEAST implausible (the default); -1 =
                           % prefer the MOST implausible the budgets
                           % still admit -- the black-swan hunt.

%% ---- the objective tiers ------------------------------------------------
%% Only the bottom tier exists so far: the ordinariness tiebreak. The
%% story tiers return with their layers, above it.
#const tier_polish    = -1.  % ordinariness tiebreak (budget.lp)

%% ---- perception (perception.lp) -----------------------------------------
#const w_unknowable = 6.   % acting on what the actor could not know
                           % (the knowledge family's one charge)


%% ------- polyscene/world.lp -------
%% world.lp -- the table-driven world projection, and shared shapes (v4).
%%
%% The v3 file, TRIMMED to what the plausibility layer (plausibility.lp)
%% actually reads. Two jobs remain:
%%
%% 1. PROJECTION. The judgment layer reads world predicates (tie,
%%    stanceAt, pressureStanding, capacity, directed); the rules
%%    deriving them are the same in every topic -- only the fluent
%%    NAMES differ -- so the rules live here and the names arrive as
%%    interface tables (tieRel, ladderRank, pressureMark,
%%    settlingClass, capacityFluent, dyadExempt). A topic that fills
%%    the tables gets the projection for free; one that supplies the
%%    projection predicates directly is untouched -- identical
%%    derivations are idempotent.
%%
%% 2. SHARED SHAPES. The derived vocabulary plausibility.lp and the topic
%%    read: the ladders' top rungs, pair-contact memory, serious
%%    coercion, stance motion (raw and direction-normalized), and the
%%    live-pressure ledger (a pressure mark the pair's own settlement
%%    stepped over stops counting as pressure). No charge, no
%%    objective -- just vocabulary.
%%
%% Still dropped from v3, with their readers: the campaign shape,
%% settledSince, pressed (readers: patterns.lp) -- each returns with
%% its layer. Back with theirs: resourceOf (chain.lp); warmBeat,
%% quarrelClosed, the derived stakes and brokered (drivers.lp).
%%
%% Reads the interface tables, reification (holds2, event2/3,
%% involved, numval via the planner) and the interface's directed/
%% actionSign/actionIntensity. Depends on tuning.lp (contact_window,
%% serious_intensity).

#defined numval/3.        % the planner's numeric layer; absent in a
                          % boolean-only task, so the capacity rules
                          % below must go quiet rather than not ground

%% ========================================================================
#program base.

% the ladder's top rung, from the interface's own facts
maxIntensity(M) :- M = #max{ L : actionIntensity(_,L) }, actionIntensity(_,M).

% ...and the stance ladder's, from the ranked-relation table
maxStanceRank(M) :- M = #max{ R : ladderRank(_,R) }, ladderRank(_,M).

%% ---- the projection at the initial state -------------------------------

% tie := any listed standing relation on the pair, either direction
tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

% stanceAt := the pair's rung on the ranked relation ladder
stanceAt(S,T,R,0) :- holds2(F,S,T,0), ladderRank(F,R).

% the pressure marks' standing at the open (the ledger proper is below)
liveMark(F,S,T,0) :- holds2(F,S,T,0), pressureMark(F).

% pressureStanding := a live mark, or the pair standing at the
% ladder's top rung (open hostilities)
pressureStanding(S,T,0) :- liveMark(_,S,T,0).
pressureStanding(S,T,0) :- stanceAt(S,T,R,0), maxStanceRank(R).

% capacity := the declared health function, per agent; each agent's
% capacity variable is its OWN resource (the causal chain's
% self-inflicted exclusion reads this)
capacity(A,X,0) :- capacityFluent(F), agent(A), numval(variable((F,A)), X, 0).
resourceOf(variable((F,A)), A) :- capacityFluent(F), agent(A).

%% ---- the derived stakes (motive/3 read structurally) --------------------
% affiliative: a positive motive on a bond fluent reads "S wants good
% relations with T" -- coercing T attacks the relationship S plays for.
% adversarial: a reason S might coerce T -- S plays against something
% of T's, or for a non-bond dyadic variable on the pair.
affiliativeStake(S,T) :- motive(S, variable((F,S,T)), W), tieFluent(F), W > 0.
affiliativeStake(S,T) :- motive(S, variable((F,T,S)), W), tieFluent(F), W > 0.
adversarialStake(S,T) :- motive(S, variable((_,T,_)), W), W < 0, agent(T).
adversarialStake(S,T) :- motive(S, variable((_,_,T)), W), W < 0, agent(T).
adversarialStake(S,T) :- motive(S, variable((F,S,T)), W), W > 0, not tieFluent(F).
adversarialStake(S,T) :- motive(S, variable((_,T)),   W), W > 0, agent(T).

%% ========================================================================
#program step(t).

%% ---- the projection at each state / beat -------------------------------

tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).

stanceAt(S,T,R,t) :- holds2(F,S,T,t), ladderRank(F,R).

capacity(A,X,t) :- capacityFluent(F), agent(A), numval(variable((F,A)), X, t).

% directed := the actor-on-actor default: a 2- or 3-argument beat
% whose first two arguments are principals, unless the class is
% exempt. A class whose pair sits elsewhere (a 4-argument schema, an
% actor->beneficiary reading) is exempted (dyadExempt) and mapped by
% the topic's own directed/4 rows -- the bus is open. Broker classes
% (brokerSymClass: arguments broker, side, side) are exempt by
% construction -- reading the broker as an actor on one side would
% feed every dyadic charge a beat that is not a dyad.
directed(N,S,T,t) :- event2(N,S,T,t),   agent(S), agent(T), not dyadExempt(N).
directed(N,S,T,t) :- event3(N,S,T,_,t), agent(S), agent(T), not dyadExempt(N),
                     not brokerSymClass(N).

%% ---- shared shapes ------------------------------------------------------

% symmetric pair-interaction memory over a short window
interacted(S,T,t) :- involved(S,t), involved(T,t), S != T, agent(S), agent(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-contact_window.

% serious coercion
coerciveBeat(S,T,t) :- directed(C,S,T,t), actionIntensity(C,L),
                       L >= serious_intensity.

% ...and the conciliatory register: any sign-neg move on the pair
warmBeat(S,T,t) :- directed(C,S,T,t), actionSign(C,neg).

% stance motion, raw (topics read these)...
downshift(S,T,t) :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 < R1.
upshift(S,T,t)   :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 > R1.

% ...and normalized (S < T), which the engine's own shape-of-change
% templates read: motion counts whichever direction the domain stores
% the stance fluent in
shiftN(S,T,t,up)   :- upshift(S,T,t),   S < T.
shiftN(S,T,t,up)   :- upshift(T,S,t),   S < T.
shiftN(S,T,t,down) :- downshift(S,T,t), S < T.
shiftN(S,T,t,down) :- downshift(T,S,t), S < T.

%% ---- the settlement ledger ----------------------------------------------
% the pair made peace on stage at t, either direction
pairCalm(S,T,t) :- directed(N,S,T,t), settlingClass(N).
pairCalm(S,T,t) :- directed(N,T,S,t), settlingClass(N).

% a pressure told at TT whose pair has SINCE settled is closed as of t
quarrelClosed(A,B,TT,t) :- coerciveBeat(A,B,TT), pairCalm(A,B,TS), TT < TS, TS < t.

%% ---- mediation ----------------------------------------------------------
% M brokered the (S,T) pair at t, read off the broker-class table
% (arguments broker, side, side -- the brokerSymClass convention)
brokered(M,S,T,t) :- event3(N,M,S,T,t), brokerSymClass(N).
brokered(M,S,T,t) :- event3(N,M,T,S,t), brokerSymClass(N).

% a mark that stood through the pair's settling beat and untouched
% since is STEPPED OVER: it no longer reads as live pressure
steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F), not steppedOver(F,S,T,t).

pressureStanding(S,T,t) :- liveMark(_,S,T,t).
pressureStanding(S,T,t) :- stanceAt(S,T,R,t), maxStanceRank(R).

%% ------- cameo/geopolitics.lp -------
%% geopolitics.lp -- the geopolitics topic: implements interface.lp for
%% the CAMEO conflict domain, and carries the irreducibly topical rules
%% the engine cannot own.
%%
%% Everything the engine (the polyscene encodings/) knows about this
%% world it reads through interface.lp; this file supplies those
%% predicates and then keeps:
%%   * the content HALVES of the shape families whose STRUCTURE the
%%     engine hoisted: coher's capitulation/groundless_campaign/
%%     moot_demand/prop_mediation, dynam's flip_flop/truce_broken/
%%     blitz_peace/dangling/loaded_gun, rational's actor-consistency
%%     charges, and the whole conciliation driver menu
%%   * the IR-doctrine family entire -- Zartman ripeness, Fearon
%%     audience costs, Leeds alliance reliability, George coercive
%%     diplomacy: named theories with no domain-independent analog,
%%     so no false generality is attempted
%%   * the record-gated role elections and the supporting cast
%%   * the abduction MENU and its rebuttals (the mechanism is engine's)
%%   * the budget POOLS: the engine sums implausibility per pool, this
%%     file declares which family lands in which pool and the caps
%%   * eight diversity AXES of its own (features.lp carries the seven
%%     generic ones and the behaviour contract): five tonal, three
%%     analyst-facing. Pure read-out, like the engine's
%%
%% Swap this file to retarget the engine; the polyscene encodings
%% (interface.lp among them) never change.

%% the domain's budgets (the engine caps each pool at these; families
%% never trade off across pools). Loosen a register with -c b_freq=30.
#const b_coher    = 6.
#const b_dynam    = 8.
#const b_rational = 6.
#const b_freq     = 6.   % scales: the freq pool cap is b_freq + 2 per beat
#const b_motive   = 6.
#const b_doctrine = 8.

% driver facts (present in a GDELT-grounded task; absent in a bare
% standalone run, where every rule reading them just goes quiet)
#defined escalationLevel/2.   % the LADDER_LEVEL table
#defined observed/4.          % pair/root reporting volumes
#defined observable/3.        % class -> CAMEO root + how the feed scores it
#defined rootRate/2.          % per-root rarity weight
#defined severity/2.          % within-root severity offsets
#defined driftRate/2.         % the record's net ladder churn
#defined motive/3.            % directed end-state stakes
#defined focalCountry/1.      % a named protagonist (task.extra_facts;
#defined antagonistCountry/1. % named opposition    absent, the record-
#defined allyCountry/1.       % named supporters    gated elections rule)

%% ========================================================================
#program base.

%% ---- principals & the core interface fills -----------------------------
% the story's principals (the compiled task also holds non-principal
% objects -- population groups -- that no pair template may range over)
country(C) :- has(C, type("country")).
agent(C)   :- country(C).

% the signed intensity ladder: the escalation classes are the positive
% (coercive) rungs, straight from the driver's LADDER_LEVEL table; the
% conciliatory classes are sign-neg. Unlisted classes are neutral
% background and get neither fact.
actionIntensity(N,L) :- escalationLevel(N,L).
actionSign(N,pos)    :- escalationLevel(N,L), L >= 1.
actionSign(N,neg)    :- thawClass(N).
actionSign(N,neg)    :- talkClass(N).

% capacity := the economy fluent (numeric level per country)
economy(C,X,0)  :- numval(variable(("economy",C)), X, 0).
capacity(C,X,0) :- economy(C,X,0).

% each country's economy is ITS OWN resource -- so the causal chain does
% not let a country self-ground a beat by spending then re-reading its
% economy (the impose_sanctions/arm_ally leverage gate, recover's ceiling)
resourceOf(variable(("economy",C)), C) :- country(C).

% tie := any standing relation on the pair, either direction. The
% engine only ever asks "are these two strangers?" (bolt); WHICH
% relations count is this list.
tieRel("hostile").   tieRel("tense").      tieRel("in_conflict"). tieRel("sanctions").
tieRel("talks").     tieRel("partners").   tieRel("allied").      tieRel("mobilized").
tieRel("dependent"). tieRel("adjacent").   tieRel("aid").         tieRel("occupies").
tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

% stanceAt := the pair's rung on the RANKED relation ladder, as a
% number (higher = more conflictual). Powers the shape-of-change
% family (bad_faith, see_saw, drift_glut) in the engine.
ladderRank("neutral",0). ladderRank("tense",1).
ladderRank("hostile",2). ladderRank("in_conflict",3).
stanceAt(S,T,R,0) :- holds2(L,S,T,0), ladderRank(L,R).

% pressureStanding := A's standing coercive posture on B: massed
% forces or sanctions in force (only while LIVE -- a posture the
% pair's own settlement stepped over exempts nothing), or open
% hostilities (read raw). The ladder_jump template accepts it as
% prelude.
pressureStanding(S,T,0) :- liveMark("mobilized",S,T,0).
pressureStanding(S,T,0) :- liveMark("sanctions",S,T,0).
pressureStanding(S,T,0) :- holds2("in_conflict",S,T,0).

% schemas whose first two arguments are not an (actor, target) country
% pair -- exempt from the directed projection
dyadExempt("mediate"). dyadExempt("mediate_conflict"). dyadExempt("divert").

%% ---- the window's directed stakes (motive/3 driver facts) --------------
% affiliative stakes: a positive motive on a tie fluent reads "S wants
% good relations with T" -- coercing T attacks the relationship S plays
% for
tieFluent("partners"). tieFluent("allied").
affiliativeStake(S,T) :- motive(S, variable((F, S, T)), W), tieFluent(F), W > 0.
affiliativeStake(S,T) :- motive(S, variable((F, T, S)), W), tieFluent(F), W > 0.
% adversarial stakes: a reason S might coerce T
adversarialStake(S,T) :- motive(S, variable((_, T, _)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((_, _, T)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((F, S, T)), W), W > 0, not tieFluent(F).
adversarialStake(S,T) :- motive(S, variable((_, T)), W), W > 0, country(T).

%% ---- record momentum (motive family + role elections read it) ----------
% the pair's pooled reporting is substantial and leans cooperative.
% Roots 01-08 are the CAMEO cooperation half; the volume floor keeps
% thin pairs from testifying, the two-thirds lean separates a warming
% channel from an ordinary contested one
coopRoot("01"). coopRoot("02"). coopRoot("03"). coopRoot("04").
coopRoot("05"). coopRoot("06"). coopRoot("07"). coopRoot("08").
observedCoop(A,B,N) :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K), coopRoot(R) }.
observedTotal(A,B,N)  :- country(A), country(B), A != B,
                  N = #sum{ K,R : observed(A,B,R,K) }.
momentum(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                 observedTotal(A,B,T1),  observedTotal(B,A,T2),
                 T1 + T2 >= 40, 3*(C1 + C2) >= 2*(T1 + T2).

%% ---- the conciliatory register (motive family) -------------------------
% the settling and tie-building classes pay full freight, mere talk is
% cheaper; the settling classes CLOSE a quarrel
thawClass("negotiate").         thawClass("deescalate").
thawClass("deescalate_relief"). thawClass("lift_sanctions").
thawClass("forge_ties").        thawClass("provide_aid").
thawClass("form_alliance").     thawClass("answer_appeal").
talkClass("consult"). talkClass("summit").
settlingClass(N) :- thawClass(N).
settlingClass("ceasefire").

% the marks a settlement can step over, and their standing at the open
pressureMark("mobilized"). pressureMark("sanctions").
liveMark(F,S,T,0) :- holds2(F,S,T,0), pressureMark(F).

% the concession classes (coher family)
concessionClass("concede_demand"). concessionClass("yield_to_pressure").
concessionClass("concede_under_duress").

%% ---- template fills the engine's generic families read ------------------
% conciliation gate: which sign-neg classes are priced, and at what
% weight -- full freight for the settling/tie-building classes, cheaper
% for talk. summit carries no gateWeight, so it is tracked but never
% priced (an unpriced probe), exactly as before.
gateWeight("negotiate",5).        gateWeight("deescalate",5).
gateWeight("deescalate_relief",5). gateWeight("lift_sanctions",5).
gateWeight("forge_ties",5).       gateWeight("provide_aid",5).
gateWeight("form_alliance",5).    gateWeight("answer_appeal",5).
gateWeight("consult",3).

% dramaturgy exemptions: genuinely repeatable classes (stutter/retold),
% the direction-blind symmetric classes (retold), and the broker pair
sustainedClass("recover"). sustainedClass("sustain_ally"). sustainedClass("offensive").
symmetricClass("negotiate"). symmetricClass("consult"). symmetricClass("summit").
symmetricClass("ceasefire"). symmetricClass("forge_ties"). symmetricClass("form_alliance").
brokerSymClass("mediate"). brokerSymClass("mediate_conflict").

% base-rate rarity (novelty family): the record's per-root weight,
% joined per class through the news-feed table, plus the within-root
% severity offset. Unlisted classes pay the engine's default.
rarity(N, W+D) :- observable(N, R, _), rootRate(R, W), severity(N, D).
rarity(N, W)   :- observable(N, R, _), rootRate(R, W), not severity(N, _).

% the SAME price, read off the pair's own record instead of the
% archive's (rootRateOn/4, priced by the grounder against what the
% board's split predicts for a dyad of that size). The engine prefers
% it for any beat whose leading arguments are the acting pair, so a
% strike between two powers who trade fire every week is charged as the
% routine it is, while the same strike between two who never have stays
% expensive.
%
% OFF by default (dyad_rarity=0): rarityOn/4 is then empty and every
% beat pays the archive-wide rarity/2, which is the pricing every
% result before this switch was generated under. Turn it on with
% -c dyad_rarity=1.
% dyadExempt classes are skipped: their first two arguments are not an
% (actor, target) pair, so the pair the engine would join on is not the
% pair the record would price.
#const dyad_rarity = 0.
rarityOn(N, A, B, W+D) :- dyad_rarity = 1, observable(N, R, _),
                          not dyadExempt(N),
                          rootRateOn(R, A, B, W), severity(N, D).
rarityOn(N, A, B, W)   :- dyad_rarity = 1, observable(N, R, _),
                          not dyadExempt(N),
                          rootRateOn(R, A, B, W), not severity(N, _).

%% ---- the abduction menu (the mechanism is the engine's) ----------------
% the analyst may posit ONE unobservable premise; the engine owns the
% at-most-one choice, the necessity minimize and the coverage floor.
% This file owns the MENU and its teeth.
candidatePremise(quiet_understanding(S,T)) :- country(S), country(T), S < T.
candidatePremise(domestic_turn(S))         :- country(S).
candidatePremise(hidden_grievance(S,T))    :- country(S), country(T), S != T.
candidatePremise(domestic_hardening(S))    :- country(S).

% the escalation premises' teeth: the assumed stake waives coher's
% groundless_campaign on the licensed direction (read below)
premiseCampaign(S,T) :- posit(hidden_grievance(S,T)).
premiseCampaign(S,T) :- posit(domestic_hardening(S)), country(T), S != T.

%% ---- the budget pools ---------------------------------------------------
% each family -> its pool; the engine sums implausibility per pool and
% caps it. The engine's hoisted families join the domain family they
% were split from, so every charge counts against exactly the cap it
% did before.
inPool(coher, p_coher).   inPool(contact, p_coher).   inPool(continuity, p_coher).
inPool(dynam, p_dynam).   inPool(pacing, p_dynam).    inPool(repetition, p_dynam).
inPool(rational, p_rational). inPool(selfinterest, p_rational).
inPool(novelty, p_freq).
inPool(motivation, p_motive).
inPool(doctrine, p_doctrine).

%% ---- roles: the protagonist (record-gated election) --------------------
protagonist(C) :- focalCountry(C).
% newsWeight(C,N) :- country(C),
%     N = #sum{ K,B,R,out : observed(C,B,R,K) ;
%               K,B,R,in  : observed(B,C,R,K) }.
% topNewsWeight(M) :- M = #max{ N : newsWeight(_,N) }.
% focalNominee(C) :- newsWeight(C,N), topNewsWeight(M), 2*N >= M.
% namedFocal :- focalCountry(_).
% someFocalNominee :- focalNominee(_).
% 1 { electedFocal(C) : focalNominee(C) } 1 :- not namedFocal, someFocalNominee.
% free election: every board country is a nominee, the solver elects
% exactly one — without this the unconditional choice below ranges
% over an empty set and 1{}1 makes the whole program UNSAT.
focalNominee(C) :- country(C).
1 { electedFocal(C) : focalNominee(C) } 1.
protagonist(C) :- electedFocal(C).
:- focalCountry(C), not country(C).
#show focalCountry(@pddl(C)) : protagonist(C).

%% ---- roles: the antagonist (record-gated election) ---------------------
antagonist(C) :- antagonistCountry(C).
contested(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                  observedTotal(A,B,T1), observedTotal(B,A,T2),
                  T1 + T2 >= 40, 3*(C1 + C2) < 2*(T1 + T2).
namedAntagonist :- antagonistCountry(_).
antagonistNominee(A) :- protagonist(F), contested(A,F), country(A), A != F.
someNominee :- antagonistNominee(_).
1 { electedAntagonist(A) : antagonistNominee(A) } :- not namedAntagonist, someNominee.
antagonist(C) :- electedAntagonist(C).
:- antagonistCountry(C), not country(C).
:- antagonistCountry(_), not protagonist(_).
:- antagonistCountry(C), protagonist(C).
#show antagonistCountry(@pddl(C)) : antagonist(C).

%% ---- roles: the supporting cast (record-gated election) ----------------
supporter(C) :- allyCountry(C).
:- allyCountry(C), not country(C).
:- allyCountry(_), not protagonist(_).
:- allyCountry(C), protagonist(C).
:- supporter(C), antagonist(C).
namedAlly :- allyCountry(_).
supporterNominee(C) :- protagonist(F), momentum(C,F), country(C), C != F, not antagonist(C).
{ electedSupporter(C) : supporterNominee(C) } :- not namedAlly.
supporter(C) :- electedSupporter(C).
#show supporterCountry(@pddl(C)) : supporter(C).

#show drivenBy/2.

%% ========================================================================
#program step(t).

%% ---- interface fills at the beat's state -------------------------------
economy(C,X,t)  :- numval(variable(("economy",C)), X, t).
capacity(C,X,t) :- economy(C,X,t).
tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).
stanceAt(S,T,R,t) :- holds2(L,S,T,t), ladderRank(L,R).
pressureStanding(S,T,t) :- liveMark("mobilized",S,T,t).
pressureStanding(S,T,t) :- liveMark("sanctions",S,T,t).
pressureStanding(S,T,t) :- holds2("in_conflict",S,T,t).

% directed := the actor-on-actor projection of event2/event3 (join_war
% carries its own actor->beneficiary reading). dyad stays the internal
% name the topical families below are written against.
dyad(N,S,T,t) :- event2(N,S,T,t), country(S), country(T), not dyadExempt(N).
dyad(N,S,T,t) :- event3(N,S,T,X,t), country(S), country(T), not dyadExempt(N).
dyad("join_war",X,S,t) :- event4("join_war",X,S,T,P,t).
directed(N,S,T,t) :- dyad(N,S,T,t).

% the relief templates' truth condition, shown for the renderer
moodSettled(t) :- event3("deescalate_relief",S,T,P,t), holds2("discontent",P,T,t-1).
moodSettled(t) :- event3("lift_sanctions",S,T,P,t),    holds2("discontent",P,T,t-1).
moodSettled(t) :- event3("withdraw_relief",S,T,P,t),   holds2("discontent",P,T,t-1).
#show moodSettled/1.

%% ==================== conciliation: the driver menu =====================
% the gated beats: a conciliatory dyad beat, and a mediation with its
% broker
thawBeat(S,T,t)     :- dyad(N,S,T,t), thawClass(N).
thawBeat(S,T,t)     :- dyad(N,S,T,t), talkClass(N).
brokerBeat(M,S,T,t) :- event3("mediate",M,S,T,t).
brokerBeat(M,S,T,t) :- event3("mediate_conflict",M,S,T,t).

% the pair made peace on stage at t, either direction
pairCalm(S,T,t) :- dyad(N,S,T,t), settlingClass(N).
pairCalm(S,T,t) :- dyad(N,T,S,t), settlingClass(N).

% a pressure told at TT whose pair has SINCE settled is closed as of t
quarrelClosed(A,B,TT,t) :- escBeat(A,B,TT), pairCalm(A,B,TS), TT < TS, TS < t.

% standing pressure expires the same way: a mark that stood through the
% settling beat and untouched since is STEPPED OVER
steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F), not steppedOver(F,S,T,t).

% --- the drivers ---
thawDriver(S,T,told_pressure(T,S),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
thawDriver(S,T,own_campaign(S,T),t)  :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(T,S,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,S,T,TT),
                                 escalationLevel(N,L), L >= 2, TT < t,
                                 not quarrelClosed(S,T,TT,t).

thawDriver(S,T,under_sanctions(T,S),t) :- thawBeat(S,T,t),
                                   liveMark("sanctions",T,S,t-1).
thawDriver(S,T,gunpoint(T,S),t)        :- thawBeat(S,T,t),
                                   liveMark("mobilized",T,S,t-1).

thawDriver(S,T,stake(S,T),t) :- thawBeat(S,T,t), affiliativeStake(S,T).
thawDriver(S,T,stake(T,S),t) :- thawBeat(S,T,t), affiliativeStake(T,S).

foe(S,U,t) :- holds2("hostile",S,U,t-1), country(S).
foe(S,U,t) :- holds2("in_conflict",S,U,t-1), country(S).
foe(S,U,t) :- holds2("mobilized",U,S,t-1), country(S).
foe(S,U,t) :- holds2("occupies",U,S,t-1), country(S).
thawDriver(S,T,common_foe(U),t) :- thawBeat(S,T,t), foe(S,U,t), foe(T,U,t),
                            U != S, U != T.

thawDriver(S,T,mutual_friend(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t),
                               friendlyTie(T,U,t), holds1("major_power",U,t-1),
                               U != S, U != T.

thawDriver(S,T,encircled(S),t) :- thawBeat(S,T,t), 3 <= #count{ U : foe(S,U,t) }.

thawDriver(S,T,mutual_hurt(S,T),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 3,
                               economy(T,Y,t-1), Y <= 3.

thawDriver(S,T,told_losses(S),t) :- thawBeat(S,T,t), economy(S,X0,0),
                             economy(S,X1,t-1), X1 < X0.

thawDriver(S,T,new_leadership(S),t) :- thawBeat(S,T,t),
                                event2("government_falls",S,P,TT), TT < t.
thawDriver(S,T,new_leadership(T),t) :- thawBeat(S,T,t),
                                event2("government_falls",T,P,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",S,_,TT), TT < t.
chainEdge(TT,t) :- thawBeat(S,T,t), event2("government_falls",T,_,TT), TT < t.

thawDriver(S,T,reciprocity(T),t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), dyad(N,T,S,TT),
                             thawClass(N), TT < t, motiveDriven(TT).

thawDriver(S,T,second_front(S,U),t) :- thawBeat(S,T,t),
                                holds2("in_conflict",S,U,t-1), U != T.

% T is embattled by U, so S can afford to warm to T -- but ONLY where U
% is not S's own friend. Unguarded, this licensed "with Israel's war
% raging, the United States extends aid to Iran": the driver read the war
% and never asked whose side S is on.
thawDriver(S,T,embattled(T,U),t) :- thawBeat(S,T,t),
                             holds2("in_conflict",T,U,t-1), U != S,
                             not holds2("initiated",T,U,t-1),
                             not friendlyTie(S,U,t).

thawDriver(S,T,trade_tie(S,T),t)  :- thawBeat(S,T,t), holds2("partners",S,T,t-1).
thawDriver(S,T,treaty_tie(S,T),t) :- thawBeat(S,T,t), holds2("allied",S,T,t-1).
thawDriver(S,T,lifeline(S,T),t)   :- thawBeat(S,T,t), holds2("dependent",S,T,t-1).
thawDriver(S,T,lifeline(T,S),t)   :- thawBeat(S,T,t), holds2("dependent",T,S,t-1).

thawDriver(S,T,aid_tie(S,T),t) :- thawBeat(S,T,t), holds2("aid",S,T,t-1).
thawDriver(S,T,aid_tie(T,S),t) :- thawBeat(S,T,t), holds2("aid",T,S,t-1).

thawDriver(S,T,occupation(S,T),t) :- thawBeat(S,T,t), holds2("occupies",S,T,t-1).
thawDriver(S,T,occupation(T,S),t) :- thawBeat(S,T,t), holds2("occupies",T,S,t-1).

friendlyTie(S,U,t) :- holds2("partners",S,U,t-1), country(S), country(U).
friendlyTie(S,U,t) :- holds2("allied",S,U,t-1), country(S), country(U).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t, motiveDriven(TT).
thawDriver(S,T,allys_peace(U),t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,U,T,TT), thawClass(N), TT < t, motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), friendlyTie(S,U,t), U != T,
                             dyad(N,T,U,TT), thawClass(N), TT < t, motiveDriven(TT).

thawDriver(S,T,standing_claim(T,S),t) :- thawBeat(S,T,t), holds2("demanded",T,S,t-1).

% the plea on record: T has appealed to S for support, so S's warmth
% toward T rides a stated reason (v20 — answer_appeal's own driver,
% and any other thaw on the dyad may cite it too)
thawDriver(S,T,appeal_on_record(T,S),t) :- thawBeat(S,T,t), holds2("appealed",T,S,t-1).

thawDriver(S,T,reform(T),t) :- thawBeat(S,T,t), holds1("reformed",T,t-1).

thawDriver(S,T,record_momentum(S,T),t) :- thawBeat(S,T,t), momentum(S,T).

% the credit names the broker whose channel the thaw actually rides:
% a later closure of the dyad's talks SPENDS an earlier brokering
% (Ukraine's channel, slammed shut at beat 2, cannot carry beat 4),
% and an earlier broker never outranks a later one
brokered(M,S,T,TT) :- brokerBeat(M,S,T,TT).
brokered(M,S,T,TT) :- brokerBeat(M,T,S,TT).
channelDark(S,T,t) :- holds2("talks",S,T,t-1), not holds2("talks",S,T,t).
brokerSpent(S,T,TT,t) :- brokered(_,S,T,TT), thawBeat(S,T,t),
                         channelDark(S,T,T2), TT < T2, T2 < t.
brokerSpent(S,T,TT,t) :- brokered(_,S,T,TT), thawBeat(S,T,t),
                         brokered(_,S,T,TT2), TT < TT2, TT2 < t.
thawDriver(S,T,brokered_channel(M),t) :- thawBeat(S,T,t), brokered(M,S,T,TT),
                                         TT < t, not brokerSpent(S,T,TT,t).
chainEdge(TT,t) :- thawBeat(S,T,t), brokered(_,S,T,TT), TT < t,
                   not brokerSpent(S,T,TT,t).

thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), economy(S,X,t-1), X <= 1.
unquiet("discontent"). unquiet("protesting"). unquiet("uprising"). unquiet("repressed").
thawDriver(S,T,strain(S),t) :- thawBeat(S,T,t), unquiet(U), holds2(U,P,S,t-1).

thawDriver(S,T,thread(S,T),t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t,
                          motiveDriven(TT).
chainEdge(TT,t) :- thawBeat(S,T,t), interacted(S,T,TT), TT < t, motiveDriven(TT).

driven(S,T,t) :- thawDriver(S,T,_,t).
drivenBy(t,R) :- thawDriver(_,_,R,t).

% --- the broker's reasons ---
brokerDriver(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), affiliativeStake(M,X),
                                disputantOf(X,S,T).
brokerDriver(M,broker_stake(M,X),t)  :- brokerBeat(M,S,T,t), adversarialStake(M,X),
                                disputantOf(X,S,T).
disputantOf(S,S,T) :- country(S), country(T), S != T.
disputantOf(T,S,T) :- country(S), country(T), S != T.
tieClass("partners"). tieClass("allied"). tieClass("aid").
brokerDriver(M,broker_tie(M,X),t)    :- brokerBeat(M,S,T,t), tieClass(F),
                                holds2(F,M,X,t-1), disputantOf(X,S,T).
brokerDriver(M,broker_crisis(S,T),t) :- brokerBeat(M,S,T,t), interacted(S,T,TT),
                                TT < t, motiveDriven(TT).
chainEdge(TT,t) :- brokerBeat(_,S,T,t), interacted(S,T,TT), TT < t, motiveDriven(TT).
brokerDriver(M,broker_neighbor(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("adjacent",M,X,t-1), disputantOf(X,S,T).
brokerDriver(M,broker_lifeline(M,X),t) :- brokerBeat(M,S,T,t),
                                  holds2("dependent",M,X,t-1), disputantOf(X,S,T).
brokerDriven(M,t) :- brokerDriver(M,_,t).
drivenBy(t,R) :- brokerDriver(_,R,t).

% --- the coercive register's reasons (shown, never gated) ---
escBeat(S,T,t) :- dyad(N,S,T,t), escalationLevel(N,L), L >= 2.
drivenBy(t,against_stake(S,T))   :- escBeat(S,T,t), adversarialStake(S,T).
drivenBy(t,under_sanctions(T,S)) :- escBeat(S,T,t), liveMark("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- escBeat(S,T,t), liveMark("mobilized",T,S,t-1).
drivenBy(t,told_pressure(T,S))   :- escBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
chainEdge(TT,t)                  :- escBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
drivenBy(t,diversion(S))         :- escBeat(S,T,t), unquiet(U), holds2(U,P,S,t-1).
drivenBy(t,standing_claim(S,T))  :- escBeat(S,T,t), holds2("demanded",S,T,t-1).
drivenBy(t,occupied(T,S))        :- escBeat(S,T,t), holds2("occupies",T,S,t-1).
drivenBy(t,ally_solidarity(U))   :- escBeat(S,T,t), friendlyTie(S,U,t),
                                    foe(U,T,t), U != T.
drivenBy(t,arming_enemy(T,U))    :- escBeat(S,T,t), holds2("aid",T,U,t-1), foe(S,U,t).

concilBeat(S,T,t) :- event2("concede_demand",S,T,t), country(S), country(T).
concilBeat(S,T,t) :- event2("concede_under_duress",S,T,t), country(S), country(T).
concilBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t), country(S), country(T).
concilBeat(S,T,t) :- event2("surrender",S,T,t), country(S), country(T).
drivenBy(t,told_pressure(T,S))   :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
chainEdge(TT,t)                  :- concilBeat(S,T,t), dyad(N,T,S,TT),
                                    escalationLevel(N,L), L >= 2, TT < t,
                                    not quarrelClosed(T,S,TT,t).
drivenBy(t,under_sanctions(T,S)) :- concilBeat(S,T,t), liveMark("sanctions",T,S,t-1).
drivenBy(t,gunpoint(T,S))        :- concilBeat(S,T,t), liveMark("mobilized",T,S,t-1).
drivenBy(t,standing_claim(T,S))  :- concilBeat(S,T,t), holds2("demanded",T,S,t-1).

patronBeat(S,T,U,t) :- event3("sustain_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("arm_ally",S,T,U,t).
patronBeat(S,T,U,t) :- event3("arm_partner",S,T,U,t).
patronBeat(S,T,U,t) :- event3("back_ally",S,U,T,t).
patronBeat(S,T,U,t) :- event4("join_war",S,U,T,P,t).
drivenBy(t,treaty_tie(S,T))    :- patronBeat(S,T,U,t), holds2("allied",S,T,t-1).
drivenBy(t,trade_tie(S,T))     :- patronBeat(S,T,U,t), holds2("partners",S,T,t-1).
drivenBy(t,aid_tie(S,T))       :- patronBeat(S,T,U,t), holds2("aid",S,T,t-1).
drivenBy(t,common_foe(U))      :- patronBeat(S,T,U,t), foe(S,U,t).
drivenBy(t,against_stake(S,U)) :- patronBeat(S,T,U,t), adversarialStake(S,U).
drivenBy(t,embattled(T,U))     :- patronBeat(S,T,U,t),
                                  holds2("in_conflict",T,U,t-1),
                                  not holds2("initiated",T,U,t-1).

drivenBy(t,opportunism(S,T))     :- escBeat(S,T,t), economy(T,X,t-1), X <= 1.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT), TT < t.
drivenBy(t,betrayal(T))          :- escBeat(S,T,t),
                                    event3("defect_to",T,S,U,TT), TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event2("renounce_alliance",T,S,TT), TT < t.
chainEdge(TT,t)                  :- escBeat(S,T,t),
                                    event3("defect_to",T,S,_,TT), TT < t.

% the mediation gate stays domain-derived: a broker beat is not a
% `directed` dyad, so the engine's conciliation gate cannot reach it.
% Family renamed motive -> motivation (pool p_motive).
implausibility(motivation, statesmanship_from_nowhere(M,S,T), t, 4) :-
    brokerBeat(M,S,T,t), not brokerDriven(M,t).

%% ==================== coherence: the coher family =======================
% conciliation needs a source of pressure (bolt and episodic are the
% engine's contact/continuity families now; capitulation and
% groundless_campaign stay here)
pressed(S,T,t) :- dyad(N,T,S,TT), escalationLevel(N,L), L >= 2, TT < t.
pressed(S,T,t) :- liveMark("sanctions",T,S,t-1).
pressed(S,T,t) :- holds2("hostile",T,S,0).
pressed(S,T,t) :- holds2("in_conflict",T,S,0).
pressed(S,T,t) :- liveMark("mobilized",T,S,t-1).
implausibility(coher, capitulation(S,T), t, 8) :-
    event2(N,S,T,t), concessionClass(N), country(S), country(T), not pressed(S,T,t).

% a campaign (the engine's shared `campaign` shape) with no adversarial
% stake behind it and no provocation is theater -- unless a stated
% premise supplies the stake the record cannot see
implausibility(coher, groundless_campaign(S,T), t, 7) :-
    campaign(S,T,t), not adversarialStake(S,T), not pressed(S,T,t),
    not premiseCampaign(S,T).

% demanding what you already have: the pair settled on stage, nothing
% since reopened the quarrel, and S now opens a coercive demand anyway.
% quarrelClosed already reads this direction for the DRIVER menu (a
% closed quarrel stops justifying a thaw); until now nothing read it as a
% PRICE, so past flip_flop's two-beat window re-escalating into a
% settlement was free. Lands in p_coher so it cannot be paid out of
% p_dynam's slack.
reopened(S,T,TS,t) :- pairCalm(S,T,TS), escBeat(S,T,TM), TS < TM, TM < t.
reopened(S,T,TS,t) :- pairCalm(S,T,TS), escBeat(T,S,TM), TS < TM, TM < t.
settledSince(S,T,t) :- pairCalm(S,T,TS), TS < t, not reopened(S,T,TS,t).
implausibility(coher, moot_demand(N,S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, settledSince(S,T,t).

%% ===================== dynamics: the dynam family =======================
% every thaw-class beat steps the pair down, plus ceasefire, stand-down
% and the capitulation folds
deescalationBeat(S,T,t) :- dyad(N,S,T,t), thawClass(N).
deescalationBeat(S,T,t) :- event2("ceasefire",S,T,t).
deescalationBeat(S,T,t) :- event2("demobilize",S,T,t).
deescalationBeat(S,T,t) :- event2("surrender",S,T,t).
deescalationBeat(S,T,t) :- event2("concede_demand",S,T,t).
deescalationBeat(S,T,t) :- event2("concede_under_duress",S,T,t).
deescalationBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t).

% flip_flop: re-escalating within two beats of a de-escalation (either
% direction on the pair) or of the pair's own mediation. Family dynam.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(S,T,TT), TT >= t-2, TT < t.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(T,S,TT), TT >= t-2, TT < t.
brokeredPair(S,T,t) :- event3("mediate",M,S,T,t).
brokeredPair(S,T,t) :- event3("mediate_conflict",M,S,T,t).
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(S,T,TT), TT >= t-2, TT < t.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(T,S,TT), TT >= t-2, TT < t.

ceasefireBetween(S,T,t) :- event2("ceasefire",S,T,t).
ceasefireBetween(S,T,t) :- event2("ceasefire",T,S,t).
implausibility(dynam, truce_broken(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, ceasefireBetween(S,T,TT), TT >= t-3, TT < t.

conflictStarted(S,T,t) :- holds2("in_conflict",S,T,t), not holds2("in_conflict",S,T,t-1).
implausibility(dynam, blitz_peace(S,T), t, 3) :-
    ceasefireBetween(S,T,t), conflictStarted(S,T,TT), TT >= t-1, TT < t.

% a coercive move is answered once the target moves on the pair in a
% later beat, or the pair stands down (dangling in check(t) charges
% what still dangles)
answered(S,T,TT) :- dyad(_,T,S,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(S,T,t),  dyad(N,S,T,TT), TT < t,
                    escalationLevel(N,L), L < 4.
answered(S,T,TT) :- event2("ceasefire",S,T,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(T,S,t),  dyad(_,S,T,TT), TT < t.

%% =================== rationality: the rational family ==================
% (kick_when_down and own_goal are the engine's selfinterest family; the
% rest stay here -- they read named CAMEO classes and the economy fluent)
implausibility(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2,
    event2("concede_demand",T,S,TT), TT >= t-2, TT < t.
implausibility(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2,
    event2("concede_under_duress",T,S,TT), TT >= t-2, TT < t.

capitulated(S,T,t) :- event2("concede_demand",S,T,t).
capitulated(S,T,t) :- event2("concede_under_duress",S,T,t).
capitulated(S,T,t) :- event2("surrender",S,T,t).
implausibility(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, capitulated(S,T,TT), TT >= t-2, TT < t.

implausibility(rational, wartime_recovery(C), t, 2) :-
    event1("recover",C,t), holds2("in_conflict",C,B,t-1).

implausibility(rational, upstream_aid(S,T), t, 7) :-
    event2("provide_aid",S,T,t),    economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event2("answer_appeal",S,T,t),  economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("sustain_ally",S,T,P,t), economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("arm_ally",S,T,P,t),     economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.
implausibility(rational, upstream_aid(S,T), t, 7) :-
    event3("arm_partner",S,T,P,t),  economy(S,XS,t-1), economy(T,XT,t-1), XS+3 <= XT.

warSupport(S,U,t) :- event3("sustain_ally",S,T,U,t).
warSupport(S,U,t) :- event3("arm_ally",S,T,U,t).
warSupport(S,U,t) :- event3("arm_partner",S,T,U,t).
warSupport(S,U,t) :- event3("back_ally",S,U,T,t).
warSupport(S,U,t) :- event4("join_war",S,U,T,P,t).
crossAligned(S,U,stake,t)  :- warSupport(S,U,t), affiliativeStake(S,U).
crossAligned(S,U,warmth,t) :- warSupport(S,U,t), momentum(S,U).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), holds2("partners",S,U,t-1).
crossAligned(S,U,tie,t)    :- warSupport(S,U,t), holds2("allied",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), holds2("aid",S,U,t-1).
crossAligned(S,U,patron,t) :- warSupport(S,U,t), holds2("aid",U,S,t-1).
implausibility(rational, cross_purposes(S,U,K), t, 5) :-
    crossAligned(S,U,K,t), not foe(S,U,t).

implausibility(rational, coerce_stake(S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, affiliativeStake(S,T), not pressed(S,T,t).

% warming to your friend's live enemy. cross_purposes above covers the
% patron classes (arm_ally/arm_partner/sustain_ally/back_ally/
% join_war) but reads
% warSupport, which the plain conciliatory register never enters -- so
% provide_aid, forge_ties and form_alliance could cross a war front for
% free. Weight 6 saturates p_rational: a story may tell this, but then
% nothing else in the pool.
implausibility(rational, wrong_side(N,S,T,U), t, 6) :-
    dyad(N,S,T,t), thawClass(N), holds2("in_conflict",T,U,t-1),
    friendlyTie(S,U,t), U != S, U != T.

reliefBeat(S,T,t) :- event3("deescalate_relief",S,T,P,t).
reliefBeat(S,T,t) :- event3("lift_sanctions",S,T,P,t).
reliefBeat(S,T,t) :- event3("withdraw_relief",S,T,P,t).
implausibility(rational, leverage_for_nothing(S,T), t, 5) :-
    reliefBeat(S,T,t), motive(S, variable((F,T)), W), W > 0,
    not holds(variable((F,T)), value(variable((F,T)),true), t).

%% ================== IR doctrine: the doctrine family ====================
% named theories, no domain-independent analog -- stays topical entire
implausibility(doctrine, unripe_peace(S,T), t, 3) :-
    event2("ceasefire",S,T,t), economy(S,XS,t-1), economy(T,XT,t-1), XS >= 4, XT >= 4.

climbDown(S,T,t) :- event2("concede_demand",S,T,t).
climbDown(S,T,t) :- event2("concede_under_duress",S,T,t).
climbDown(S,T,t) :- event2("deescalate",S,T,t).
hurt(S,TT,t) :- economy(S,X1,TT), economy(S,X2,t-1), X2 < X1.
loudTalk(S,T,TT) :- event2("threaten",S,T,TT).
loudTalk(S,T,TT) :- event2("demand",S,T,TT).
loudTalk(S,T,TT) :- event2("press_demands",S,T,TT).
implausibility(doctrine, audience_cost(S,T), t, 5) :-
    climbDown(S,T,t), loudTalk(S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

% the ultimatum that evaporated. audience_cost above prices the SAME
% actor's visible climb-down; it says nothing when the loud talker never
% climbs down because the OTHER side resolves the quarrel -- so a
% grievance stated on the record could dissolve into a settlement at no
% cost to the actor who staked its credibility on it. The T2 > TT guard
% is the point: a concession the pair made BEFORE the demand cannot
% retroactively justify it.
gotConcession(S,T,TT) :- loudTalk(S,T,TT), concilBeat(T,S,T2), T2 > TT.
gotConcession(S,T,TT) :- loudTalk(S,T,TT), reliefBeat(T,S,T2), T2 > TT.

implausibility(doctrine, abandonment(A,B), t, 4) :-
    event2("renounce_alliance",A,B,t), holds2("in_conflict",B,C,t-1).
implausibility(doctrine, abandonment(A,B), t, 4) :-
    event3("defect_to",A,B,C,t), holds2("in_conflict",B,D,t-1).

implausibility(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,4),
    holds1("major_power",S,t-1), not holds1("revisionist",S,t-1),
    not holds2("sanctions",S,T,t-1).

%% ========================= the abduction menu ===========================
% a posited premise is a driver like any other (the engine owns the
% posit choice, the necessity minimize, the coverage floor)
premiseDriver(S,T,quiet_understanding(S,T),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(S,T)).
premiseDriver(S,T,quiet_understanding(T,S),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(T,S)).
premiseDriver(S,T,domestic_turn(S),t)         :- thawBeat(S,T,t),
                                        posit(domestic_turn(S)).
premiseDriver(S,T,hidden_grievance(S,T),t)    :- escBeat(S,T,t),
                                        posit(hidden_grievance(S,T)).
premiseDriver(S,T,domestic_hardening(S),t)    :- escBeat(S,T,t),
                                        posit(domestic_hardening(S)).
driven(S,T,t) :- premiseDriver(S,T,_,t), thawBeat(S,T,t).
drivenBy(t,A) :- premiseDriver(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise
:- posit(domestic_turn(S)), escBeat(S,_,t).
:- posit(quiet_understanding(S,T)), escBeat(S,T,t).
:- posit(quiet_understanding(S,T)), escBeat(T,S,t).
:- posit(hidden_grievance(S,T)), thawBeat(S,T,t).
:- posit(domestic_hardening(S)), thawBeat(S,_,t).

%% ========================= the supporting cast ==========================
% the ticket: help in any register (the engine owns the depth/spine
% objectives; helpBeat/spineHelp/disloyal read named classes, so they
% stay here, and the supporter's own bid rides the engine's @3 tier)
helpBeat(C,t) :- patronBeat(C,F,U,t), protagonist(F).
helpBeat(C,t) :- event2("provide_aid",C,F,t), protagonist(F).
helpBeat(C,t) :- event2("answer_appeal",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",F,C,t), protagonist(F).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(S).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(T).
helpBeat(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).
supportiveDyad("arm_ally"). supportiveDyad("arm_partner").
spineHelp(C,t) :- patronBeat(C,F,U,t), protagonist(F), antagonist(U).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(S), antagonist(T).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(T), antagonist(S).
spineHelp(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).
disloyal(C,t) :- dyad(N,C,F,t), escalationLevel(N,L), L >= 2,
                 protagonist(F), not supportiveDyad(N).
disloyal(C,t) :- patronBeat(C,A,U,t), antagonist(A).
disloyal(C,t) :- event2("provide_aid",C,A,t), antagonist(A).
disloyal(C,t) :- event2("answer_appeal",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",A,C,t), antagonist(A).
:- supporter(C), disloyal(C,t).

%% ---- the opposition ticket's domain hook -------------------------------
% the engine runs the clash ticket (hasClash over roleClash); this file
% disqualifies a clash the protagonist buys off within two beats --
% scripted opposition punches no ticket
dismissedClash(A,TT) :- roleClash(A,TT), event2("concede_demand",F,A,T2),
                        protagonist(F), T2 > TT, T2 <= TT+2.
dismissedClash(A,TT) :- roleClash(A,TT), event2("concede_under_duress",F,A,T2),
                        protagonist(F), T2 > TT, T2 <= TT+2.

%% ========================================================================
#program check(t).

%% ---- the budget pools (the engine caps each; freq scales with t) -------
poolCap(p_coher,    b_coher,      t) :- query(t).
poolCap(p_dynam,    b_dynam,      t) :- query(t).
poolCap(p_rational, b_rational,   t) :- query(t).
poolCap(p_freq,     b_freq + 2*t, t) :- query(t).
poolCap(p_motive,   b_motive,     t) :- query(t).
poolCap(p_doctrine, b_doctrine,   t) :- query(t).

%% ---- coher charge judged at the horizon --------------------------------
% dead-end mediation: a disputant that never acts on its own ANYWHERE in
% the telling is a prop; brokering a dispute where one side is a prop
% reaches off-record purely for breadth -- the opened channel leads
% nowhere (the classic "mediate a background hostility to farm a new
% counterpart" move). Whole-story, so query-gated; charged in the coher
% pool, where (with b_coher) an off-record mediation can no longer also
% carry a dangling beat. Mediations that set up real, recurring action
% are untouched, since both sides then act.
everActs(C) :- actor(C,TT).
implausibility(coher, prop_mediation(M,S,T), TT, 4) :-
    query(t), brokerBeat(M,S,T,TT), not everActs(S).
implausibility(coher, prop_mediation(M,S,T), TT, 4) :-
    query(t), brokerBeat(M,S,T,TT), not everActs(T).

%% ---- dynam charges judged at the horizon -------------------------------
% escalation that dangles: a coercive move the target never answers.
% The last two beats get a REDUCED rate (their answer may fall past the
% horizon).
implausibility(dynam, dangling(N,S,T), TT, 5) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), TT <= t-2.
implausibility(dynam, dangling(N,S,T), TT, 2) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), TT > t-2.

% the loaded gun: the pair made peace on stage, yet forces massed
% BEFORE the settlement still stand trained at the close
implausibility(dynam, loaded_gun(A,B), t, 3) :-
    query(t), pairCalm(A,B,TS), holds2("mobilized",A,B,TS),
    holds2("mobilized",A,B,t).

%% ---- doctrine charge judged at the horizon -----------------------------
% Fearon's audience cost, completed: S stated a demand on the record, the
% pair then settled, and S never extracted a concession for it. Whole-
% story (the settlement may fall any number of beats later), so
% query-gated and charged at the loud beat.
implausibility(doctrine, cheap_talk(S,T), TT, 4) :-
    query(t), loudTalk(S,T,TT), pairCalm(S,T,TS), TS > TT,
    not gotConcession(S,T,TT).

%% ---- the supporting cast's ticket and bid ------------------------------
hasHelped(C) :- helpBeat(C,_).
:- query(t), supporter(C), not hasHelped(C).
engagedSupporter(C) :- supporter(C), spineHelp(C,_).
:- query(t), electedSupporter(C), not engagedSupporter(C).
#maximize { 2@3,C : engagedSupporter(C) }.
% ...and a per-beat term, mirroring the antagonist's answeredSpine: with
% the C-keyed bid alone, three supporter beats scored exactly what one
% did, so a broker could open a channel in beat 1 and vanish. Keyed on
% (C,TT) -- O(cast x horizon), not the 4-tuple the note below warns about.
#maximize { 1@3,C,TT : spineHelp(C,TT) }.

%% ---- diversity features: the topic's tonal axes ------------------------
% The engine's features.lp carries the generic axes and #shows
% feature/2; these read this topic's tonal vocabulary (actionSign, the
% stance ladder), so they live here. Same discipline as the engine
% module: pure read-out, no constraint, no objective -- and aggregate
% keys stay O(horizon): the beat-sign projection counts BEATS, because
% keying on raw (TT,C,SS,T2) tuples makes the assignment aggregate
% enumerate a candidate value per possible subset of thousands of
% candidates (the grounding blowup of 2026-07).
% The featureAxis facts enrol each axis in the engine's behaviour
% contract (features.lp): name one to --spread and the solver
% enumerates scenarios distinct on it.
featureAxis(coercive_beats; conciliatory_beats; net_stance_drift;
            opening_sign; terminal_sign).

beatSign(TT,G) :- directed(C,_,_,TT), actionSign(C,G).

% [FREE] count of coercive (sign-pos) beats
feature(coercive_beats, N) :- query(t), N = #count{ TT : beatSign(TT,pos) }.

% [FREE] count of conciliatory (sign-neg) beats
feature(conciliatory_beats, N) :- query(t), N = #count{ TT : beatSign(TT,neg) }.

% [FREE] net stance drift over the telling: escalations minus deescalations
feature(net_stance_drift, V) :- query(t),
    V = #sum{ 1,SS,T2,TT : upshift(SS,T2,TT) ; -1,SS,T2,TT : downshift(SS,T2,TT) }.

% [FREE] sign of the opening beat (categorical: pos/neg)
feature(opening_sign, G) :- query(t),
    directed(C,SS,T2,TF), actionSign(C,G), TF = #min{ TT : acted(TT) }.

% [FREE] sign of the closing beat (categorical: pos/neg)
feature(terminal_sign, G) :- query(t),
    directed(C,SS,T2,TL), actionSign(C,G), TL = #max{ TT : acted(TT) }.

%% ---- diversity features: the analyst axes ------------------------------
% The tonal axes above read the telling's texture; these read it the
% way a scenario exercise is briefed -- how the focal quarrel ends, how
% it closed, who else stepped in. Each maps to a named IR question the
% way the doctrine family's charges do. Values are compound terms
% naming their participants -- mediated(M,F,A), tense(F,A) -- which
% the engine's Scenario._value renders unwrapped; spreading on an axis
% therefore also separates tellings that differ only on WHO fills the
% reading, which is the analyst's notion of different too. Same
% discipline again: pure read-out, query-guarded, aggregate keys
% O(horizon). All three are undefined when the record elects no
% antagonist (the feature table shows a dot) -- spreading on them
% presumes a focal quarrel.
featureAxis(focal_terminal_relation; settlement_mode; third_party_entry).

% the two principals and everyone else, shared by the axes below
focalSide(C)  :- protagonist(C).
focalSide(C)  :- antagonist(C).
thirdParty(X) :- country(X), not focalSide(X).

% [FREE] where the focal pair STANDS when the story closes -- war-
% termination's first question: same beats, different end-state is a
% different scenario. The pair's ladder rung when it sits above
% neutral (exactly one level holds, and a standing tie does not soften
% an open quarrel: allied-and-hostile reads hostile), else the warmest
% standing tie, else neutral. The value NAMES the pair --
% tense(united_states, iran), protagonist first (every scale relation
% is symmetric, so the order is convention, not direction) -- so the
% feature table reads self-contained even when the roles themselves
% vary across tellings. One emit rule per relation, because a function
% name cannot be a variable.
focalScale("in_conflict",3).  focalScale("hostile",2).   focalScale("tense",1).
focalScale("neutral",0).
focalScale("talks",-1).       focalScale("partners",-2). focalScale("allied",-3).
focalRead(R) :- query(t), protagonist(F), antagonist(A), holds2(L,F,A,t), focalScale(L,R).
focalRead(R) :- query(t), protagonist(F), antagonist(A), holds2(L,A,F,t), focalScale(L,R).
focalHot(R)  :- focalRead(R), R > 0.
someFocalHot :- focalHot(_).
focalTerm(L) :- query(t), R = #max{ RR : focalHot(RR) }, focalScale(L,R).
focalTerm(L) :- query(t), not someFocalHot,
    R = #min{ RR : focalRead(RR) }, focalScale(L,R).
feature(focal_terminal_relation, in_conflict(F,A)) :-
    focalTerm("in_conflict"), protagonist(F), antagonist(A).
feature(focal_terminal_relation, hostile(F,A)) :-
    focalTerm("hostile"),     protagonist(F), antagonist(A).
feature(focal_terminal_relation, tense(F,A)) :-
    focalTerm("tense"),       protagonist(F), antagonist(A).
feature(focal_terminal_relation, neutral(F,A)) :-
    focalTerm("neutral"),     protagonist(F), antagonist(A).
feature(focal_terminal_relation, talks(F,A)) :-
    focalTerm("talks"),       protagonist(F), antagonist(A).
feature(focal_terminal_relation, partners(F,A)) :-
    focalTerm("partners"),    protagonist(F), antagonist(A).
feature(focal_terminal_relation, allied(F,A)) :-
    focalTerm("allied"),      protagonist(F), antagonist(A).

% [FREE] HOW the focal quarrel closed, if it did -- war termination's
% victory-or-negotiation distinction: the register of the pair's last
% closing beat, standing only while no focal re-escalation follows it.
% The value names the deciding actor:
%   capitulation(S)  a concession-class beat -- S is the side that yielded
%   mediated(M,F,A)  a settling beat a brokered channel preceded -- M is
%                    the broker of the LAST channel before the close,
%                    F and A the pair it brokered (protagonist first,
%                    the focal_terminal_relation convention, so the
%                    column reads self-contained when the roles vary
%                    across tellings)
%   mutual           a settling beat the pair reached on its own
%   none             no standing close -- or no on-stage quarrel at all
% (Any prior mediation of the pair counts as the channel; the driver
% menu's brokerSpent bookkeeping is pricing, not read-out.)
focalCalm(TT)      :- query(t), protagonist(F), antagonist(A), pairCalm(F,A,TT).
focalCapit(F,TT)   :- query(t), protagonist(F), antagonist(A), concilBeat(F,A,TT).
focalCapit(A,TT)   :- query(t), protagonist(F), antagonist(A), concilBeat(A,F,TT).
focalStorm(TT)     :- query(t), protagonist(F), antagonist(A), escBeat(F,A,TT).
focalStorm(TT)     :- query(t), protagonist(F), antagonist(A), escBeat(A,F,TT).
focalChannel(M,TT) :- query(t), protagonist(F), antagonist(A), brokered(M,F,A,TT).

focalClose(TT, capitulation(S)) :- focalCapit(S,TT).
channelBefore(TT)  :- focalCalm(TT), focalChannel(_,T2), T2 < TT.
lastChannel(TT,T2) :- focalCalm(TT), channelBefore(TT),
    T2 = #max{ TC : focalChannel(_,TC), TC < TT }.
focalClose(TT, mediated(M,F,A)) :- lastChannel(TT,T2), focalChannel(M,T2),
    protagonist(F), antagonist(A).
focalClose(TT, mutual)      :- focalCalm(TT), not channelBefore(TT).
someFocalClose     :- focalClose(_,_).
lastFocalClose(TT) :- someFocalClose, TT = #max{ T2 : focalClose(T2,_) }.
closeUndone        :- lastFocalClose(TT), focalStorm(TM), TM > TT.
focalStands        :- someFocalClose, not closeUndone.
feature(settlement_mode, M)    :- query(t), lastFocalClose(TT), focalClose(TT,M),
    not closeUndone.
feature(settlement_mode, none) :- query(t), protagonist(_), antagonist(_),
    not focalStands.

% [FREE] the deepest OUTSIDE entry into the focal quarrel -- the
% conflict-diffusion question: does it stay bilateral or
% internationalize, and how deep. none < diplomatic (a brokered
% channel) < material (aid, arms or backing to a principal) < combat
% (joining the war itself). The value names the entrant AND the side
% the entry served -- the FIRST country in at the deepest register,
% one per telling: the deepest register wins, the earliest beat there
% decides, and a beat carries one event. patron-of-the-protagonist and
% patron-of-the-antagonist are opposite scenarios, so material and
% combat carry the principal too:
%   diplomatic(M,F,A)     M brokered a channel between the pair -- no
%                         side to name (a broker serves both); F and A
%                         protagonist-first, the mediated convention
%   material(X,B)         X aided, armed or backed principal B
%   combat(X,B)           X joined the war for principal B
%   combat(X,against(V))  X joined a war ON principal V for an outsider
% patronBeat covers join_war too, so a combat entry also derives the
% material rung; the max keeps the deepest.
focalEntry(1,M,TT) :- focalChannel(M,TT).
focalEntry(2,X,TT) :- query(t), patronBeat(X,B,V,TT), thirdParty(X), focalSide(B).
focalEntry(3,X,TT) :- query(t), event4("join_war",X,V,B,P,TT), thirdParty(X), focalSide(B).
focalEntry(3,X,TT) :- query(t), event4("join_war",X,V,B,P,TT), thirdParty(X), focalSide(V).
someFocalEntry  :- focalEntry(_,_,_).
deepestEntry(D) :- someFocalEntry, D = #max{ DD : focalEntry(DD,_,_) }.
firstEntry(D,TT) :- deepestEntry(D), TT = #min{ T2 : focalEntry(D,_,T2) }.
feature(third_party_entry, diplomatic(M,F,A)) :- query(t), firstEntry(1,TT), focalEntry(1,M,TT),
    protagonist(F), antagonist(A).
feature(third_party_entry, material(X,B)) :- query(t), firstEntry(2,TT), focalEntry(2,X,TT),
    patronBeat(X,B,_,TT), focalSide(B).
feature(third_party_entry, combat(X,B))   :- query(t), firstEntry(3,TT), focalEntry(3,X,TT),
    event4("join_war",X,_,B,_,TT), focalSide(B).
feature(third_party_entry, combat(X,against(V))) :- query(t), firstEntry(3,TT), focalEntry(3,X,TT),
    event4("join_war",X,V,B,_,TT), focalSide(V), not focalSide(B).
feature(third_party_entry, none) :- query(t), protagonist(_), antagonist(_),
    not someFocalEntry.

%% ---- analyst axes, parked ----------------------------------------------
% Three more, implemented and commented out -- each earns a column, but
% the three above are the core cut. To enrol one, uncomment its block
% (rules AND featureAxis line); nothing else changes.

% [FREE] peak_intensity -- the hottest rung ANY beat reaches (0-4).
% Crisis bargaining treats how hot it got and where it ended as
% independent dimensions: brinkmanship-then-settlement and a simmer
% can share an end-state and are different scenarios.
% featureAxis(peak_intensity).
% feature(peak_intensity, V) :- query(t),
%     V = #max{ 0 ; L,TT : dyad(N,_,_,TT), escalationLevel(N,L) }.

% [FREE] realignment -- alliance-politics churn: how many beats redraw
% the alignment map. The abandonment/entrapment axis the doctrine
% family prices, read as a count.
% featureAxis(realignment).
% realignClass("form_alliance"). realignClass("defect_to").
% realignClass("renounce_alliance").
% feature(realignment, N) :- query(t),
%     N = #count{ TT : dyad(C,_,_,TT), realignClass(C) }.

% [FREE] domestic_dimension -- does domestic politics drive the board:
% a government falls, or a coercive beat fires with unrest at home
% behind it (the diversion driver). Diversionary-war theory's axis.
% featureAxis(domestic_dimension).
% domesticBeat(TT) :- event2("government_falls",_,_,TT).
% domesticBeat(TT) :- drivenBy(TT,diversion(_)).
% someDomesticBeat :- domesticBeat(_).
% feature(domestic_dimension, yes) :- query(t), someDomesticBeat.
% feature(domestic_dimension, no)  :- query(t), not someDomesticBeat.


%% ------- run facts -------
enable(drivers).

%% ------- exogenous world model -------
driftWhile(variable(("economy", constant("russia"))),  -1, 2,
           variable(("in_conflict", constant("russia"), constant("ukraine")))).
driftWhile(variable(("economy", constant("ukraine"))), -1, 2,
           variable(("in_conflict", constant("russia"), constant("ukraine")))).
driftWhile(variable(("economy", constant("russia"))),  -1, 2,
           variable(("in_conflict", constant("ukraine"), constant("russia")))).
driftWhile(variable(("economy", constant("ukraine"))), -1, 2,
           variable(("in_conflict", constant("ukraine"), constant("russia")))).
scheduledEvent(russia_protests, 3).
eventSets(russia_protests,
          variable(("protesting", constant("russia_pop"), constant("russia"))),
          true).

%% ------- perception world model -------
%% covert operations are hidden: only the initiating power sees them
covertClass("covert_op").

