%% Complete logic program of CAMEOScenarioGenerator (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the generate section grounds base, step(1..horizon),
%% check(horizon), raises the query(horizon) external and solves the full
%% horizon in one shot (the driver additionally deepens in stages — same
%% program, same optimum). Without a clingo binary, the pip
%% wheel runs it too: python -c "from clingo.script import enable_python; \
%%   enable_python(); from clingo.application import *; \
%%   clingo_main(Application(), ['<this file>'])"

%% ------- task facts (compiled by ASPPlanner) -------
action(action(("arm_ally",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, T != ADV, S != ADV.
action(action(("arm_ally_0",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, T != ADV, S != ADV.
action(action(("attack",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("attack_0",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("back_ally",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")).
action(action(("back_ally_0",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")).
action(action(("backslide",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("ceasefire",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("concede",G,P))) :- has(G, type("country")), has(P, type("group")).
action(action(("concede_demand",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("condemn",S,G,P))) :- has(S, type("country")), has(G, type("country")), has(P, type("group")).
action(action(("condemn_aggression",X,S,T))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")).
action(action(("consult",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("counter_sanctions",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("crackdown",G,P))) :- has(G, type("country")), has(P, type("group")).
action(action(("crush_uprising",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("cut_aid",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("cut_aid_0",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("cut_aid_1",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("deescalate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("deescalate_relief",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("defect_to",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("demand",S,T))) :- has(S, type("country")), has(T, type("country")), S != T, initialState(variable(("revisionist",S)), value(variable(("revisionist",S)), true)).
action(action(("demobilize",A,T))) :- has(A, type("country")), has(T, type("country")), A != T.
action(action(("divert",G,T,P))) :- has(G, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("ease_repression",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("expel_diplomats",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("expel_diplomats_0",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("exploit_occupation",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("forge_ties",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("form_alliance",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_0",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_1",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_2",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_3",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_4",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_5",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("form_alliance_6",A,B,C))) :- has(A, type("country")), has(B, type("country")), has(C, type("country")), A != B, A != C, B != C.
action(action(("government_falls",G,P))) :- has(G, type("country")), has(P, type("group")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("impose_sanctions",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("impose_sanctions_0",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("join_war",X,S,T,P))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")), has(P, type("group")), X != S, initialState(variable(("population_of",P,S)), value(variable(("population_of",P,S)), true)).
action(action(("join_war_0",X,S,T,P))) :- has(X, type("country")), has(S, type("country")), has(T, type("country")), has(P, type("group")), X != S, initialState(variable(("population_of",P,S)), value(variable(("population_of",P,S)), true)).
action(action(("liberate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("lift_sanctions",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("mediate",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_0",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_1",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_2",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_conflict",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_conflict_0",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_conflict_1",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mediate_conflict_2",M,S,T))) :- has(M, type("country")), has(S, type("country")), has(T, type("country")), S != T.
action(action(("mobilize",A,T))) :- has(A, type("country")), has(T, type("country")), A != T.
action(action(("negotiate",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("occupy",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("offensive",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("press_demands",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("protest",P,G))) :- has(P, type("group")), has(G, type("country")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("provide_aid",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("recover",C))) :- has(C, type("country")).
action(action(("reject_mediation",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("renounce_alliance",A,B))) :- has(A, type("country")), has(B, type("country")), A != B.
action(action(("renounce_alliance_0",A,B))) :- has(A, type("country")), has(B, type("country")), A != B.
action(action(("renounce_alliance_1",A,B))) :- has(A, type("country")), has(B, type("country")), A != B.
action(action(("reward_reform",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("reward_reform_0",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("rise_up",P,G))) :- has(P, type("group")), has(G, type("country")), initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
action(action(("sanction_dependent",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)), initialState(variable(("dependent",T,S)), value(variable(("dependent",T,S)), true)).
action(action(("sanction_supplier",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)), initialState(variable(("dependent",S,T)), value(variable(("dependent",S,T)), true)).
action(action(("skirmish",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("adjacent",S,T)), value(variable(("adjacent",S,T)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("strike",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("major_power",S)), value(variable(("major_power",S)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("strike_0",S,T,P))) :- has(S, type("country")), has(T, type("country")), has(P, type("group")), S != T, initialState(variable(("major_power",S)), value(variable(("major_power",S)), true)), initialState(variable(("population_of",P,T)), value(variable(("population_of",P,T)), true)).
action(action(("summit",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("surrender",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("sustain_ally",S,T,ADV))) :- has(S, type("country")), has(T, type("country")), has(ADV, type("country")), S != T, S != ADV, T != ADV.
action(action(("threaten",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("withdraw",S,T))) :- has(S, type("country")), has(T, type("country")), S != T.
action(action(("yield_to_pressure",G,T,P))) :- has(G, type("country")), has(T, type("country")), has(P, type("group")), G != T, initialState(variable(("population_of",P,G)), value(variable(("population_of",P,G)), true)).
boolean(false).
boolean(true).
numEffect(action(("arm_ally",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("arm_ally",S,T,ADV))).
numEffect(action(("arm_ally_0",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("arm_ally_0",S,T,ADV))).
numEffect(action(("attack",S,T,P)), variable(("economy",S)), -2) :- action(action(("attack",S,T,P))).
numEffect(action(("attack",S,T,P)), variable(("economy",T)), -2) :- action(action(("attack",S,T,P))).
numEffect(action(("attack_0",S,T,P)), variable(("economy",S)), -2) :- action(action(("attack_0",S,T,P))).
numEffect(action(("attack_0",S,T,P)), variable(("economy",T)), -2) :- action(action(("attack_0",S,T,P))).
numEffect(action(("concede_demand",S,T)), variable(("economy",S)), -1) :- action(action(("concede_demand",S,T))).
numEffect(action(("concede_demand",S,T)), variable(("economy",T)), 1) :- action(action(("concede_demand",S,T))).
numEffect(action(("crush_uprising",G,P)), variable(("economy",G)), -1) :- action(action(("crush_uprising",G,P))).
numEffect(action(("exploit_occupation",S,T,P)), variable(("economy",S)), 1) :- action(action(("exploit_occupation",S,T,P))).
numEffect(action(("exploit_occupation",S,T,P)), variable(("economy",T)), -1) :- action(action(("exploit_occupation",S,T,P))).
numEffect(action(("government_falls",G,P)), variable(("economy",G)), -1) :- action(action(("government_falls",G,P))).
numEffect(action(("impose_sanctions",S,T,P)), variable(("economy",S)), -1) :- action(action(("impose_sanctions",S,T,P))).
numEffect(action(("impose_sanctions",S,T,P)), variable(("economy",T)), -1) :- action(action(("impose_sanctions",S,T,P))).
numEffect(action(("impose_sanctions_0",S,T,P)), variable(("economy",S)), -1) :- action(action(("impose_sanctions_0",S,T,P))).
numEffect(action(("impose_sanctions_0",S,T,P)), variable(("economy",T)), -1) :- action(action(("impose_sanctions_0",S,T,P))).
numEffect(action(("join_war",X,S,T,P)), variable(("economy",S)), -2) :- action(action(("join_war",X,S,T,P))).
numEffect(action(("join_war",X,S,T,P)), variable(("economy",X)), -2) :- action(action(("join_war",X,S,T,P))).
numEffect(action(("join_war_0",X,S,T,P)), variable(("economy",S)), -2) :- action(action(("join_war_0",X,S,T,P))).
numEffect(action(("join_war_0",X,S,T,P)), variable(("economy",X)), -2) :- action(action(("join_war_0",X,S,T,P))).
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
numEffect(action(("strike_0",S,T,P)), variable(("economy",S)), -2) :- action(action(("strike_0",S,T,P))).
numEffect(action(("strike_0",S,T,P)), variable(("economy",T)), -2) :- action(action(("strike_0",S,T,P))).
numEffect(action(("sustain_ally",S,T,ADV)), variable(("economy",S)), -1) :- action(action(("sustain_ally",S,T,ADV))).
numEffect(action(("sustain_ally",S,T,ADV)), variable(("economy",T)), 1) :- action(action(("sustain_ally",S,T,ADV))).
numPrecondition(action(("arm_ally",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally",S,T,ADV))).
numPrecondition(action(("arm_ally",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally",S,T,ADV))).
numPrecondition(action(("arm_ally_0",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally_0",S,T,ADV))).
numPrecondition(action(("arm_ally_0",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("arm_ally_0",S,T,ADV))).
numPrecondition(action(("attack",S,T,P)), le, expr(none, 3), expr(variable(("economy",S)), 0)) :- action(action(("attack",S,T,P))).
numPrecondition(action(("attack_0",S,T,P)), le, expr(none, 3), expr(variable(("economy",S)), 0)) :- action(action(("attack_0",S,T,P))).
numPrecondition(action(("attack_0",S,T,P)), lt, expr(variable(("economy",T)), 1), expr(variable(("economy",S)), 0)) :- action(action(("attack_0",S,T,P))).
numPrecondition(action(("concede_demand",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("concede_demand",S,T))).
numPrecondition(action(("defect_to",A,B,C)), lt, expr(variable(("economy",B)), 0), expr(variable(("economy",C)), 0)) :- action(action(("defect_to",A,B,C))).
numPrecondition(action(("impose_sanctions",S,T,P)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 2)) :- action(action(("impose_sanctions",S,T,P))).
numPrecondition(action(("impose_sanctions_0",S,T,P)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 2)) :- action(action(("impose_sanctions_0",S,T,P))).
numPrecondition(action(("join_war",X,S,T,P)), le, expr(none, 3), expr(variable(("economy",X)), 0)) :- action(action(("join_war",X,S,T,P))).
numPrecondition(action(("join_war_0",X,S,T,P)), le, expr(none, 3), expr(variable(("economy",X)), 0)) :- action(action(("join_war_0",X,S,T,P))).
numPrecondition(action(("join_war_0",X,S,T,P)), lt, expr(variable(("economy",S)), 1), expr(variable(("economy",X)), 0)) :- action(action(("join_war_0",X,S,T,P))).
numPrecondition(action(("liberate",S,T)), le, expr(variable(("economy",T)), 0), expr(none, 0)) :- action(action(("liberate",S,T))).
numPrecondition(action(("mobilize",A,T)), le, expr(none, 2), expr(variable(("economy",A)), 0)) :- action(action(("mobilize",A,T))).
numPrecondition(action(("occupy",S,T,P)), le, expr(variable(("economy",T)), 0), expr(none, 0)) :- action(action(("occupy",S,T,P))).
numPrecondition(action(("offensive",S,T,P)), le, expr(none, 2), expr(variable(("economy",S)), 0)) :- action(action(("offensive",S,T,P))).
numPrecondition(action(("provide_aid",S,T)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("provide_aid",S,T))).
numPrecondition(action(("recover",C)), le, expr(variable(("economy",C)), 0), expr(none, 9)) :- action(action(("recover",C))).
numPrecondition(action(("strike",S,T,P)), le, expr(none, 4), expr(variable(("economy",S)), 0)) :- action(action(("strike",S,T,P))).
numPrecondition(action(("strike_0",S,T,P)), le, expr(none, 4), expr(variable(("economy",S)), 0)) :- action(action(("strike_0",S,T,P))).
numPrecondition(action(("strike_0",S,T,P)), lt, expr(variable(("economy",T)), 1), expr(variable(("economy",S)), 0)) :- action(action(("strike_0",S,T,P))).
numPrecondition(action(("surrender",S,T)), le, expr(variable(("economy",S)), 0), expr(none, 0)) :- action(action(("surrender",S,T))).
numPrecondition(action(("sustain_ally",S,T,ADV)), le, expr(none, 1), expr(variable(("economy",S)), 0)) :- action(action(("sustain_ally",S,T,ADV))).
numPrecondition(action(("sustain_ally",S,T,ADV)), lt, expr(variable(("economy",T)), 0), expr(variable(("economy",S)), 0)) :- action(action(("sustain_ally",S,T,ADV))).
numVariable(variable(("economy",C))) :- has(C, type("country")).
postcondition(action(("arm_ally",S,T,ADV)), effect(unconditional), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("arm_ally",S,T,ADV))).
postcondition(action(("arm_ally_0",S,T,ADV)), effect(unconditional), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("arm_ally_0",S,T,ADV))).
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
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("allied",T,S)), value(variable(("allied",T,S)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), true)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), true)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("attack_0",S,T,P)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("attack_0",S,T,P))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("hostile",S,X)), value(variable(("hostile",S,X)), true)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("neutral",S,X)), value(variable(("neutral",S,X)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("neutral",X,S)), value(variable(("neutral",X,S)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("tense",S,X)), value(variable(("tense",S,X)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally",X,S,T)), effect(unconditional), variable(("tense",X,S)), value(variable(("tense",X,S)), false)) :- action(action(("back_ally",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("hostile",S,X)), value(variable(("hostile",S,X)), true)) :- action(action(("back_ally_0",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("back_ally_0",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("neutral",S,X)), value(variable(("neutral",S,X)), false)) :- action(action(("back_ally_0",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("neutral",X,S)), value(variable(("neutral",X,S)), false)) :- action(action(("back_ally_0",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("tense",S,X)), value(variable(("tense",S,X)), false)) :- action(action(("back_ally_0",X,S,T))).
postcondition(action(("back_ally_0",X,S,T)), effect(unconditional), variable(("tense",X,S)), value(variable(("tense",X,S)), false)) :- action(action(("back_ally_0",X,S,T))).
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
postcondition(action(("crackdown",G,P)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), false)) :- action(action(("crackdown",G,P))).
postcondition(action(("crackdown",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("crackdown",G,P))).
postcondition(action(("crush_uprising",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), true)) :- action(action(("crush_uprising",G,P))).
postcondition(action(("crush_uprising",G,P)), effect(unconditional), variable(("uprising",P,G)), value(variable(("uprising",P,G)), false)) :- action(action(("crush_uprising",G,P))).
postcondition(action(("cut_aid",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), false)) :- action(action(("cut_aid",S,T))).
postcondition(action(("cut_aid_0",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), false)) :- action(action(("cut_aid_0",S,T))).
postcondition(action(("cut_aid_1",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), false)) :- action(action(("cut_aid_1",S,T))).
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
postcondition(action(("expel_diplomats_0",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("expel_diplomats_0",S,T))).
postcondition(action(("expel_diplomats_0",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("expel_diplomats_0",S,T))).
postcondition(action(("exploit_occupation",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("exploit_occupation",S,T,P))).
postcondition(action(("forge_ties",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("forge_ties",S,T))).
postcondition(action(("forge_ties",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), true)) :- action(action(("forge_ties",S,T))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance",A,B,C))).
postcondition(action(("form_alliance_0",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_0",A,B,C))).
postcondition(action(("form_alliance_0",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_0",A,B,C))).
postcondition(action(("form_alliance_0",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_0",A,B,C))).
postcondition(action(("form_alliance_0",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_0",A,B,C))).
postcondition(action(("form_alliance_1",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_1",A,B,C))).
postcondition(action(("form_alliance_1",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_1",A,B,C))).
postcondition(action(("form_alliance_1",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_1",A,B,C))).
postcondition(action(("form_alliance_1",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_1",A,B,C))).
postcondition(action(("form_alliance_2",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_2",A,B,C))).
postcondition(action(("form_alliance_2",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_2",A,B,C))).
postcondition(action(("form_alliance_2",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_2",A,B,C))).
postcondition(action(("form_alliance_2",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_2",A,B,C))).
postcondition(action(("form_alliance_3",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_3",A,B,C))).
postcondition(action(("form_alliance_3",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_3",A,B,C))).
postcondition(action(("form_alliance_3",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_3",A,B,C))).
postcondition(action(("form_alliance_3",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_3",A,B,C))).
postcondition(action(("form_alliance_4",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_4",A,B,C))).
postcondition(action(("form_alliance_4",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_4",A,B,C))).
postcondition(action(("form_alliance_4",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_4",A,B,C))).
postcondition(action(("form_alliance_4",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_4",A,B,C))).
postcondition(action(("form_alliance_5",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_5",A,B,C))).
postcondition(action(("form_alliance_5",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_5",A,B,C))).
postcondition(action(("form_alliance_5",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_5",A,B,C))).
postcondition(action(("form_alliance_5",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_5",A,B,C))).
postcondition(action(("form_alliance_6",A,B,C)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("form_alliance_6",A,B,C))).
postcondition(action(("form_alliance_6",A,B,C)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), true)) :- action(action(("form_alliance_6",A,B,C))).
postcondition(action(("form_alliance_6",A,B,C)), effect(unconditional), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), true)) :- action(action(("form_alliance_6",A,B,C))).
postcondition(action(("form_alliance_6",A,B,C)), effect(unconditional), variable(("fresh_alliance",B,A)), value(variable(("fresh_alliance",B,A)), true)) :- action(action(("form_alliance_6",A,B,C))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("discontent",P,G)), value(variable(("discontent",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("reformed",G)), value(variable(("reformed",G)), true)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("repressed",P,G)), value(variable(("repressed",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("government_falls",G,P)), effect(unconditional), variable(("uprising",P,G)), value(variable(("uprising",P,G)), false)) :- action(action(("government_falls",G,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
postcondition(action(("impose_sanctions_0",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("impose_sanctions_0",S,T,P))).
postcondition(action(("impose_sanctions_0",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("impose_sanctions_0",S,T,P))).
postcondition(action(("impose_sanctions_0",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("impose_sanctions_0",S,T,P))).
postcondition(action(("impose_sanctions_0",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("impose_sanctions_0",S,T,P))).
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
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("allied",S,X)), value(variable(("allied",S,X)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("discontent",P,S)), value(variable(("discontent",P,S)), true)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("hostile",S,X)), value(variable(("hostile",S,X)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("hostile",X,S)), value(variable(("hostile",X,S)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("in_conflict",S,X)), value(variable(("in_conflict",S,X)), true)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("in_conflict",X,S)), value(variable(("in_conflict",X,S)), true)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("initiated",X,S)), value(variable(("initiated",X,S)), true)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("partners",S,X)), value(variable(("partners",S,X)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("partners",X,S)), value(variable(("partners",X,S)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("talks",S,X)), value(variable(("talks",S,X)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("join_war_0",X,S,T,P)), effect(unconditional), variable(("talks",X,S)), value(variable(("talks",X,S)), false)) :- action(action(("join_war_0",X,S,T,P))).
postcondition(action(("liberate",S,T)), effect(unconditional), variable(("occupies",T,S)), value(variable(("occupies",T,S)), false)) :- action(action(("liberate",S,T))).
postcondition(action(("lift_sanctions",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
postcondition(action(("lift_sanctions",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("lift_sanctions",S,T,P))).
postcondition(action(("mediate",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate",M,S,T))).
postcondition(action(("mediate",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate",M,S,T))).
postcondition(action(("mediate_0",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_0",M,S,T))).
postcondition(action(("mediate_0",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_0",M,S,T))).
postcondition(action(("mediate_1",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_1",M,S,T))).
postcondition(action(("mediate_1",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_1",M,S,T))).
postcondition(action(("mediate_2",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_2",M,S,T))).
postcondition(action(("mediate_2",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_2",M,S,T))).
postcondition(action(("mediate_conflict",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
postcondition(action(("mediate_conflict",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
postcondition(action(("mediate_conflict_0",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_conflict_0",M,S,T))).
postcondition(action(("mediate_conflict_0",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_conflict_0",M,S,T))).
postcondition(action(("mediate_conflict_1",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_conflict_1",M,S,T))).
postcondition(action(("mediate_conflict_1",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_conflict_1",M,S,T))).
postcondition(action(("mediate_conflict_2",M,S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("mediate_conflict_2",M,S,T))).
postcondition(action(("mediate_conflict_2",M,S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), true)) :- action(action(("mediate_conflict_2",M,S,T))).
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
postcondition(action(("press_demands",S,T)), effect(unconditional), variable(("demanded",S,T)), value(variable(("demanded",S,T)), true)) :- action(action(("press_demands",S,T))).
postcondition(action(("protest",P,G)), effect(unconditional), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("protest",P,G))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("provide_aid",S,T)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), true)) :- action(action(("provide_aid",S,T))).
postcondition(action(("reject_mediation",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("reject_mediation",S,T))).
postcondition(action(("reject_mediation",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("reject_mediation",S,T))).
postcondition(action(("renounce_alliance",A,B)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("renounce_alliance",A,B))).
postcondition(action(("renounce_alliance",A,B)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), false)) :- action(action(("renounce_alliance",A,B))).
postcondition(action(("renounce_alliance_0",A,B)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("renounce_alliance_0",A,B))).
postcondition(action(("renounce_alliance_0",A,B)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), false)) :- action(action(("renounce_alliance_0",A,B))).
postcondition(action(("renounce_alliance_1",A,B)), effect(unconditional), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("renounce_alliance_1",A,B))).
postcondition(action(("renounce_alliance_1",A,B)), effect(unconditional), variable(("allied",B,A)), value(variable(("allied",B,A)), false)) :- action(action(("renounce_alliance_1",A,B))).
postcondition(action(("reward_reform",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("reward_reform",S,T,P))).
postcondition(action(("reward_reform",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("reward_reform",S,T,P))).
postcondition(action(("reward_reform_0",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), false)) :- action(action(("reward_reform_0",S,T,P))).
postcondition(action(("reward_reform_0",S,T,P)), effect(unconditional), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("reward_reform_0",S,T,P))).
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
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("allied",T,S)), value(variable(("allied",T,S)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("discontent",P,T)), value(variable(("discontent",P,T)), true)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("in_conflict",T,S)), value(variable(("in_conflict",T,S)), true)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("initiated",S,T)), value(variable(("initiated",S,T)), true)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("partners",T,S)), value(variable(("partners",T,S)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("strike_0",S,T,P))).
postcondition(action(("strike_0",S,T,P)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("strike_0",S,T,P))).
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
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("hostile",T,S)), value(variable(("hostile",T,S)), true)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("talks",T,S)), value(variable(("talks",T,S)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("tense",S,T)), value(variable(("tense",S,T)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("threaten",S,T)), effect(unconditional), variable(("tense",T,S)), value(variable(("tense",T,S)), false)) :- action(action(("threaten",S,T))).
postcondition(action(("withdraw",S,T)), effect(unconditional), variable(("occupies",S,T)), value(variable(("occupies",S,T)), false)) :- action(action(("withdraw",S,T))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("hostile",G,T)), value(variable(("hostile",G,T)), true)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("hostile",T,G)), value(variable(("hostile",T,G)), true)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("in_conflict",G,T)), value(variable(("in_conflict",G,T)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("in_conflict",T,G)), value(variable(("in_conflict",T,G)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("initiated",G,T)), value(variable(("initiated",G,T)), false)) :- action(action(("yield_to_pressure",G,T,P))).
postcondition(action(("yield_to_pressure",G,T,P)), effect(unconditional), variable(("initiated",T,G)), value(variable(("initiated",T,G)), false)) :- action(action(("yield_to_pressure",G,T,P))).
precondition(action(("arm_ally",S,T,ADV)), variable(("allied",S,T)), value(variable(("allied",S,T)), true)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_ally",S,T,ADV)), variable(("hostile",T,ADV)), value(variable(("hostile",T,ADV)), true)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_ally",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), false)) :- action(action(("arm_ally",S,T,ADV))).
precondition(action(("arm_ally_0",S,T,ADV)), variable(("allied",S,T)), value(variable(("allied",S,T)), true)) :- action(action(("arm_ally_0",S,T,ADV))).
precondition(action(("arm_ally_0",S,T,ADV)), variable(("in_conflict",T,ADV)), value(variable(("in_conflict",T,ADV)), true)) :- action(action(("arm_ally_0",S,T,ADV))).
precondition(action(("arm_ally_0",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), false)) :- action(action(("arm_ally_0",S,T,ADV))).
precondition(action(("attack",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("attack",S,T,P))).
precondition(action(("attack",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("attack",S,T,P))).
precondition(action(("attack",S,T,P)), variable(("mobilized",T,S)), value(variable(("mobilized",T,S)), false)) :- action(action(("attack",S,T,P))).
precondition(action(("attack_0",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("attack_0",S,T,P))).
precondition(action(("attack_0",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("attack_0",S,T,P))).
precondition(action(("back_ally",X,S,T)), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally",X,S,T)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally",X,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally",X,S,T)), variable(("neutral",X,S)), value(variable(("neutral",X,S)), true)) :- action(action(("back_ally",X,S,T))).
precondition(action(("back_ally_0",X,S,T)), variable(("allied",X,S)), value(variable(("allied",X,S)), false)) :- action(action(("back_ally_0",X,S,T))).
precondition(action(("back_ally_0",X,S,T)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("back_ally_0",X,S,T))).
precondition(action(("back_ally_0",X,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("back_ally_0",X,S,T))).
precondition(action(("back_ally_0",X,S,T)), variable(("tense",X,S)), value(variable(("tense",X,S)), true)) :- action(action(("back_ally_0",X,S,T))).
precondition(action(("backslide",G,P)), variable(("reformed",G)), value(variable(("reformed",G)), true)) :- action(action(("backslide",G,P))).
precondition(action(("ceasefire",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("ceasefire",S,T))).
precondition(action(("ceasefire",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("ceasefire",S,T))).
precondition(action(("concede",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("concede",G,P))).
precondition(action(("concede_demand",S,T)), variable(("demanded",T,S)), value(variable(("demanded",T,S)), true)) :- action(action(("concede_demand",S,T))).
precondition(action(("concede_demand",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("concede_demand",S,T))).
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
precondition(action(("crackdown",G,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("crackdown",G,P))).
precondition(action(("crush_uprising",G,P)), variable(("uprising",P,G)), value(variable(("uprising",P,G)), true)) :- action(action(("crush_uprising",G,P))).
precondition(action(("cut_aid",S,T)), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("cut_aid",S,T))).
precondition(action(("cut_aid",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("cut_aid",S,T))).
precondition(action(("cut_aid_0",S,T)), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("cut_aid_0",S,T))).
precondition(action(("cut_aid_0",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("cut_aid_0",S,T))).
precondition(action(("cut_aid_1",S,T)), variable(("aid",S,T)), value(variable(("aid",S,T)), true)) :- action(action(("cut_aid_1",S,T))).
precondition(action(("cut_aid_1",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("cut_aid_1",S,T))).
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
precondition(action(("expel_diplomats",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("expel_diplomats",S,T))).
precondition(action(("expel_diplomats_0",S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("expel_diplomats_0",S,T))).
precondition(action(("expel_diplomats_0",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("expel_diplomats_0",S,T))).
precondition(action(("exploit_occupation",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("exploit_occupation",S,T,P))).
precondition(action(("forge_ties",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("forge_ties",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), false)) :- action(action(("forge_ties",S,T))).
precondition(action(("form_alliance",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("hostile",A,C)), value(variable(("hostile",A,C)), true)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("hostile",B,C)), value(variable(("hostile",B,C)), true)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("neutral",A,B)), value(variable(("neutral",A,B)), true)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("hostile",A,C)), value(variable(("hostile",A,C)), true)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("in_conflict",B,C)), value(variable(("in_conflict",B,C)), true)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("neutral",A,B)), value(variable(("neutral",A,B)), true)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_0",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_0",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("hostile",B,C)), value(variable(("hostile",B,C)), true)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("in_conflict",A,C)), value(variable(("in_conflict",A,C)), true)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("neutral",A,B)), value(variable(("neutral",A,B)), true)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_1",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_1",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("in_conflict",A,C)), value(variable(("in_conflict",A,C)), true)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("in_conflict",B,C)), value(variable(("in_conflict",B,C)), true)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("neutral",A,B)), value(variable(("neutral",A,B)), true)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_2",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_2",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("hostile",A,C)), value(variable(("hostile",A,C)), true)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("hostile",B,C)), value(variable(("hostile",B,C)), true)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("partners",A,B)), value(variable(("partners",A,B)), true)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_3",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_3",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("hostile",A,C)), value(variable(("hostile",A,C)), true)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("in_conflict",B,C)), value(variable(("in_conflict",B,C)), true)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("partners",A,B)), value(variable(("partners",A,B)), true)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_4",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_4",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("hostile",B,C)), value(variable(("hostile",B,C)), true)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("in_conflict",A,C)), value(variable(("in_conflict",A,C)), true)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("partners",A,B)), value(variable(("partners",A,B)), true)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_5",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_5",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("allied",A,B)), value(variable(("allied",A,B)), false)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), false)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), false)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("in_conflict",A,C)), value(variable(("in_conflict",A,C)), true)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("in_conflict",B,C)), value(variable(("in_conflict",B,C)), true)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("partners",A,B)), value(variable(("partners",A,B)), true)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("form_alliance_6",A,B,C)), variable(("tense",A,B)), value(variable(("tense",A,B)), false)) :- action(action(("form_alliance_6",A,B,C))).
precondition(action(("government_falls",G,P)), variable(("uprising",P,G)), value(variable(("uprising",P,G)), true)) :- action(action(("government_falls",G,P))).
precondition(action(("impose_sanctions",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("impose_sanctions",S,T,P))).
precondition(action(("impose_sanctions",S,T,P)), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
precondition(action(("impose_sanctions",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("impose_sanctions",S,T,P))).
precondition(action(("impose_sanctions_0",S,T,P)), variable(("dependent",S,T)), value(variable(("dependent",S,T)), false)) :- action(action(("impose_sanctions_0",S,T,P))).
precondition(action(("impose_sanctions_0",S,T,P)), variable(("dependent",T,S)), value(variable(("dependent",T,S)), false)) :- action(action(("impose_sanctions_0",S,T,P))).
precondition(action(("impose_sanctions_0",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("impose_sanctions_0",S,T,P))).
precondition(action(("impose_sanctions_0",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("impose_sanctions_0",S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("mobilized",S,X)), value(variable(("mobilized",S,X)), false)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war",X,S,T,P)), variable(("mobilized",X,S)), value(variable(("mobilized",X,S)), true)) :- action(action(("join_war",X,S,T,P))).
precondition(action(("join_war_0",X,S,T,P)), variable(("allied",X,T)), value(variable(("allied",X,T)), true)) :- action(action(("join_war_0",X,S,T,P))).
precondition(action(("join_war_0",X,S,T,P)), variable(("hostile",X,S)), value(variable(("hostile",X,S)), true)) :- action(action(("join_war_0",X,S,T,P))).
precondition(action(("join_war_0",X,S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("join_war_0",X,S,T,P))).
precondition(action(("join_war_0",X,S,T,P)), variable(("mobilized",X,S)), value(variable(("mobilized",X,S)), true)) :- action(action(("join_war_0",X,S,T,P))).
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
precondition(action(("mediate",M,S,T)), variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate",M,S,T)), variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_0",M,S,T)), variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_0",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_1",M,S,T)), variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_1",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_2",M,S,T)), variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_2",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict",M,S,T)), variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate_conflict",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("neutral",M,S)), value(variable(("neutral",M,S)), true)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_0",M,S,T)), variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_conflict_0",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("neutral",M,T)), value(variable(("neutral",M,T)), true)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_1",M,S,T)), variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_conflict_1",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("hostile",M,S)), value(variable(("hostile",M,S)), false)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("hostile",M,T)), value(variable(("hostile",M,T)), false)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("in_conflict",M,S)), value(variable(("in_conflict",M,S)), false)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("in_conflict",M,T)), value(variable(("in_conflict",M,T)), false)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("partners",M,S)), value(variable(("partners",M,S)), true)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mediate_conflict_2",M,S,T)), variable(("partners",M,T)), value(variable(("partners",M,T)), true)) :- action(action(("mediate_conflict_2",M,S,T))).
precondition(action(("mobilize",A,T)), variable(("hostile",A,T)), value(variable(("hostile",A,T)), true)) :- action(action(("mobilize",A,T))).
precondition(action(("mobilize",A,T)), variable(("mobilized",A,T)), value(variable(("mobilized",A,T)), false)) :- action(action(("mobilize",A,T))).
precondition(action(("negotiate",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("negotiate",S,T))).
precondition(action(("negotiate",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("negotiate",S,T))).
precondition(action(("occupy",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("occupy",S,T,P))).
precondition(action(("occupy",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("occupy",S,T,P))).
precondition(action(("occupy",S,T,P)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), false)) :- action(action(("occupy",S,T,P))).
precondition(action(("offensive",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("offensive",S,T,P))).
precondition(action(("offensive",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("offensive",S,T,P))).
precondition(action(("press_demands",S,T)), variable(("demanded",S,T)), value(variable(("demanded",S,T)), false)) :- action(action(("press_demands",S,T))).
precondition(action(("press_demands",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("press_demands",S,T))).
precondition(action(("protest",P,G)), variable(("discontent",P,G)), value(variable(("discontent",P,G)), true)) :- action(action(("protest",P,G))).
precondition(action(("provide_aid",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("partners",S,T)), value(variable(("partners",S,T)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("provide_aid",S,T)), variable(("sanctions",T,S)), value(variable(("sanctions",T,S)), false)) :- action(action(("provide_aid",S,T))).
precondition(action(("reject_mediation",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("reject_mediation",S,T))).
precondition(action(("reject_mediation",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), true)) :- action(action(("reject_mediation",S,T))).
precondition(action(("renounce_alliance",A,B)), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
precondition(action(("renounce_alliance",A,B)), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), false)) :- action(action(("renounce_alliance",A,B))).
precondition(action(("renounce_alliance",A,B)), variable(("tense",A,B)), value(variable(("tense",A,B)), true)) :- action(action(("renounce_alliance",A,B))).
precondition(action(("renounce_alliance_0",A,B)), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("renounce_alliance_0",A,B))).
precondition(action(("renounce_alliance_0",A,B)), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), false)) :- action(action(("renounce_alliance_0",A,B))).
precondition(action(("renounce_alliance_0",A,B)), variable(("hostile",A,B)), value(variable(("hostile",A,B)), true)) :- action(action(("renounce_alliance_0",A,B))).
precondition(action(("renounce_alliance_1",A,B)), variable(("allied",A,B)), value(variable(("allied",A,B)), true)) :- action(action(("renounce_alliance_1",A,B))).
precondition(action(("renounce_alliance_1",A,B)), variable(("fresh_alliance",A,B)), value(variable(("fresh_alliance",A,B)), false)) :- action(action(("renounce_alliance_1",A,B))).
precondition(action(("renounce_alliance_1",A,B)), variable(("in_conflict",A,B)), value(variable(("in_conflict",A,B)), true)) :- action(action(("renounce_alliance_1",A,B))).
precondition(action(("reward_reform",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("reward_reform",S,T,P))).
precondition(action(("reward_reform",S,T,P)), variable(("reformed",T)), value(variable(("reformed",T)), true)) :- action(action(("reward_reform",S,T,P))).
precondition(action(("reward_reform",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("reward_reform",S,T,P))).
precondition(action(("reward_reform_0",S,T,P)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("reward_reform_0",S,T,P))).
precondition(action(("reward_reform_0",S,T,P)), variable(("reformed",T)), value(variable(("reformed",T)), true)) :- action(action(("reward_reform_0",S,T,P))).
precondition(action(("reward_reform_0",S,T,P)), variable(("sanctions",S,T)), value(variable(("sanctions",S,T)), true)) :- action(action(("reward_reform_0",S,T,P))).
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
precondition(action(("strike",S,T,P)), variable(("mobilized",T,S)), value(variable(("mobilized",T,S)), false)) :- action(action(("strike",S,T,P))).
precondition(action(("strike_0",S,T,P)), variable(("hostile",S,T)), value(variable(("hostile",S,T)), true)) :- action(action(("strike_0",S,T,P))).
precondition(action(("strike_0",S,T,P)), variable(("mobilized",S,T)), value(variable(("mobilized",S,T)), true)) :- action(action(("strike_0",S,T,P))).
precondition(action(("summit",S,T)), variable(("neutral",S,T)), value(variable(("neutral",S,T)), true)) :- action(action(("summit",S,T))).
precondition(action(("summit",S,T)), variable(("talks",S,T)), value(variable(("talks",S,T)), false)) :- action(action(("summit",S,T))).
precondition(action(("surrender",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), true)) :- action(action(("surrender",S,T))).
precondition(action(("sustain_ally",S,T,ADV)), variable(("mobilized",T,ADV)), value(variable(("mobilized",T,ADV)), true)) :- action(action(("sustain_ally",S,T,ADV))).
precondition(action(("sustain_ally",S,T,ADV)), variable(("partners",S,T)), value(variable(("partners",S,T)), true)) :- action(action(("sustain_ally",S,T,ADV))).
precondition(action(("threaten",S,T)), variable(("allied",S,T)), value(variable(("allied",S,T)), false)) :- action(action(("threaten",S,T))).
precondition(action(("threaten",S,T)), variable(("tense",S,T)), value(variable(("tense",S,T)), true)) :- action(action(("threaten",S,T))).
precondition(action(("withdraw",S,T)), variable(("in_conflict",S,T)), value(variable(("in_conflict",S,T)), false)) :- action(action(("withdraw",S,T))).
precondition(action(("withdraw",S,T)), variable(("occupies",S,T)), value(variable(("occupies",S,T)), true)) :- action(action(("withdraw",S,T))).
precondition(action(("yield_to_pressure",G,T,P)), variable(("in_conflict",G,T)), value(variable(("in_conflict",G,T)), true)) :- action(action(("yield_to_pressure",G,T,P))).
precondition(action(("yield_to_pressure",G,T,P)), variable(("protesting",P,G)), value(variable(("protesting",P,G)), true)) :- action(action(("yield_to_pressure",G,T,P))).
type(type("country")).
type(type("group")).
variable(variable(("adjacent",A,B))) :- has(A, type("country")), has(B, type("country")).
variable(variable(("aid",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("allied",A,B))) :- has(A, type("country")), has(B, type("country")).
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
variable(variable(("talks",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("tense",S,T))) :- has(S, type("country")), has(T, type("country")).
variable(variable(("uprising",P,G))) :- has(P, type("group")), has(G, type("country")).

%% ------- driver facts (observed counts, option facts) -------
observable(@q("arm-ally"), "07", @q("dyadic")).
observable(@q("attack"), "19", @q("dyadic")).
observable(@q("back-ally"), "15", @q("dyadic")).
observable(@q("backslide"), "17", @q("country-pop")).
observable(@q("ceasefire"), "08", @q("dyadic")).
observable(@q("concede"), "08", @q("country-pop")).
observable(@q("concede-demand"), "08", @q("dyadic")).
observable(@q("condemn"), "11", @q("dyadic")).
observable(@q("condemn-aggression"), "11", @q("dyadic")).
observable(@q("consult"), "04", @q("dyadic")).
observable(@q("counter-sanctions"), "17", @q("dyadic")).
observable(@q("crackdown"), "17", @q("country-pop")).
observable(@q("crush-uprising"), "17", @q("country-pop")).
observable(@q("cut-aid"), "16", @q("dyadic")).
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
observable(@q("press-demands"), "10", @q("dyadic")).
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
observable(@q("threaten"), "13f", @q("dyadic")).
observable(@q("withdraw"), "08", @q("dyadic")).
observable(@q("yield-to-pressure"), "08", @q("dyadic")).
escalationLevel(@q("arm-ally"), 2).
escalationLevel(@q("attack"), 4).
escalationLevel(@q("backslide"), 1).
escalationLevel(@q("counter-sanctions"), 2).
escalationLevel(@q("crackdown"), 2).
escalationLevel(@q("crush-uprising"), 4).
escalationLevel(@q("cut-aid"), 2).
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
escalationLevel(@q("threaten"), 2).
severity(@q("attack"), 2).
severity(@q("backslide"), 1).
severity(@q("ceasefire"), 1).
severity(@q("concede-demand"), 4).
severity(@q("crush-uprising"), 3).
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
rootRate("03", 3).
rootRate("04", 1).
rootRate("05", 2).
rootRate("06", 4).
rootRate("07", 3).
rootRate("08", 3).
rootRate("10", 5).
rootRate("11", 3).
rootRate("12", 4).
rootRate("13f", 6).
rootRate("14", 6).
rootRate("15", 7).
rootRate("16", 5).
rootRate("17", 3).
rootRate("19", 2).

%% ------- base encoding (exactly-one rule filtered out) -------
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Sequential horizon encoding, multi-shot (iclingo-style).
%
% Parts:
%   base     -- the task facts (added by the planner) and the initial state.
%   step(t)  -- exactly one action at timestep t, its effects, and inertia.
%   check(t) -- the goal test at timestep t, gated on the external query(t)
%               so a deepening search can retire the test of horizon t and
%               move on to t+1 without regrounding earlier steps.
%
% The planner grounds base + check(0), then incrementally step(t) + check(t)
% for t = 1, 2, ... releasing query(t-1) each time. A fixed-horizon solve
% grounds base, step(1..h), check(h) in one go and sets query(h).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Predicates that may legitimately be absent from a task's facts.
% occurs/2 is absent until the first step(t) part is grounded (horizon 0).
#defined occurs/2.
#defined action/1.
#defined goal/2.
#defined numGoal/3.
#defined precondition/3.
#defined postcondition/4.
#defined numVariable/1.
#defined numPrecondition/4.
#defined numEffect/3.
#defined numAssign/3.
#show occurs/2.
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Establish initial state
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program base.
holds(Variable,Value,0) :- initialState(Variable,Value).
% Numeric fluents: numval projects a numeric variable's holds atom to its
% integer; the pseudo-variable `none` carries constant-only comparison sides.
numval(none,0,0).
numval(V,X,0) :- holds(V,value(V,X),0); numVariable(V).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Perform actions
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program step(t).
% Check preconditions
:- occurs(Action,t); precondition(Action,Variable,Value); not holds(Variable,Value,(t-1)).
% Numeric preconditions: linear comparisons of value(V)+C sides at t-1.
:- occurs(A,t); numPrecondition(A,lt,expr(V1,C1),expr(V2,C2)); numval(V1,X1,(t-1)); numval(V2,X2,(t-1)); (X1+C1) >= (X2+C2).
:- occurs(A,t); numPrecondition(A,le,expr(V1,C1),expr(V2,C2)); numval(V1,X1,(t-1)); numval(V2,X2,(t-1)); (X1+C1) > (X2+C2).
:- occurs(A,t); numPrecondition(A,eq,expr(V1,C1),expr(V2,C2)); numval(V1,X1,(t-1)); numval(V2,X2,(t-1)); (X1+C1) != (X2+C2).
% Apply effects
caused(Variable,Value,t) :- occurs(Action,t); postcondition(Action,Effect,Variable,Value); holds(VariablePre,ValuePre,(t-1)): precondition(Effect,VariablePre,ValuePre).
% Numeric effects: constant-delta updates and constant assignments.
caused(V,value(V,(X+D)),t) :- occurs(A,t); numEffect(A,V,D); holds(V,value(V,X),(t-1)).
caused(V,value(V,K),t) :- occurs(A,t); numAssign(A,V,K).
% Inertia
modified(Variable,t) :- caused(Variable,Value,t).
holds(Variable,Value,t) :- caused(Variable,Value,t).
holds(variable(V),Value,t) :- holds(variable(V),Value,(t-1)); not modified(variable(V),t).
numval(none,0,t).
numval(V,X,t) :- holds(V,value(V,X),t); numVariable(V).
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Verify that goal is met
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
#program check(t).
#external query(t). [false]
:- query(t); goal(Variable,Value); not holds(Variable,Value,t).
% Numeric goals: linear comparisons of value(V)+C sides at the goal step,
% evaluated against numval(_, _, t) exactly as numeric preconditions are at t-1.
:- query(t); numGoal(lt,expr(V1,C1),expr(V2,C2)); numval(V1,X1,t); numval(V2,X2,t); (X1+C1) >= (X2+C2).
:- query(t); numGoal(le,expr(V1,C1),expr(V2,C2)); numval(V1,X1,t); numval(V2,X2,t); (X1+C1) > (X2+C2).
:- query(t); numGoal(eq,expr(V1,C1),expr(V2,C2)); numval(V1,X1,t); numval(V2,X2,t); (X1+C1) != (X2+C2).

