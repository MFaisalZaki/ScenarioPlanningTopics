%% descriptors.lp -- trajectory -> descriptor abstraction.
%% Provenance: Wack (HBR 1985) predetermined elements; Schwartz (1991,
%% "Art of the Long View") critical-uncertainty axes; Dator (2009) four
%% generic futures, mapped here onto economy arcs
%% (growth / collapse / steady~discipline / reversal~transform).
%% Descriptors are the ONLY vocabulary stage-2 selection sees.

#program base.
% escalation ladder (peak-intensity descriptor)
lvlf("attack",4).  lvlf("strike",4).   lvlf("offensive",4).  lvlf("occupy",4).
lvlf("join_war",4). lvlf("liberate",4). lvlf("crush_uprising",4).
lvlf("skirmish",3).
lvlf("impose_sanctions",2). lvlf("sanction_dependent",2). lvlf("sanction_supplier",2).
lvlf("threaten",2). lvlf("demand",2).  lvlf("mobilize",2). lvlf("arm_ally",2).
lvlf("cut_aid",2).  lvlf("expel_diplomats",2). lvlf("crackdown",2).
lvlf("exploit_occupation",2).
lvlf("reject_mediation",1). lvlf("renounce_alliance",1). lvlf("backslide",1).
lvlf("defect_to",1). lvlf("divert",1).

apk(0).
everconf(S,T) :- h2("in_conflict",S,T,0), S < T.

#program step(t).
apk(L)        :- beatname(N,t), lvlf(N,L).
everconf(S,T) :- h2("in_conflict",S,T,t), S < T.
fell(G)       :- occ2("government_falls",G,P,t).

#program check(t).
% conflict outcome per pair that ever fought
desc(war(S,T), ongoing) :- everconf(S,T), h2("in_conflict",S,T,t).
desc(war(S,T), settled) :- everconf(S,T), not h2("in_conflict",S,T,t).

% geographic scope of violence
desc(scope, contained) :- #count{ S,T : everconf(S,T) } <= 1.
desc(scope, spread)    :- #count{ S,T : everconf(S,T) } >= 2.

% peak escalation reached anywhere in the story
desc(peak, L) :- L = #max{ X : apk(X) }.

% political order
somefall :- fell(G).
desc(order, upended) :- somefall.
desc(order, intact)  :- not somefall.

% economy arc per country (Dator mapping, precedence chain)
emin(C,M)       :- country(C), M = #min{ X,TT : econ(C,X,TT) }.
cls(C,collapse) :- econ(C,X0,0), econ(C,XH,t), XH <= 0.
cls(C,collapse) :- econ(C,X0,0), econ(C,XH,t), XH <= X0 - 3.
cls(C,reversal) :- econ(C,X0,0), econ(C,XH,t), emin(C,M), M <= X0 - 2,
                   XH >= X0, not cls(C,collapse).
cls(C,growth)   :- econ(C,X0,0), econ(C,XH,t), XH > X0,
                   not cls(C,reversal), not cls(C,collapse).
cls(C,steady)   :- country(C), not cls(C,collapse), not cls(C,reversal),
                   not cls(C,growth).
desc(econ(C), K) :- cls(C,K).

% predetermined elements (Wack): must hold in EVERY generated trajectory,
% so they are enforced at generation time, not merely at selection time.
:- query(t), predet(D,S), not desc(D,S).
