%% toy-launch.lp -- implements interface.lp for the product-launch domain.
%% This is the ONLY file that changes between geopolitics and firms: it
%% fills the same abstract predicates geopolitics.lp fills, and the
%% polyscene encodings (interface.lp among them) are byte-for-byte the
%% same.
%%
%% It is deliberately SMALL -- just the interface fills plus one three-
%% clause driver menu -- to show that the generic families (bolt,
%% ladder_jump, thaw_from_nowhere, the dramaturgy pair, and more) come
%% entirely from the engine.

#program base.

%% ---- principals --------------------------------------------------------
firm(F)  :- has(F, type("firm")).
agent(F) :- firm(F).

%% ---- the signed intensity ladder over market/PR moves ------------------
actionIntensity("poach",1).  actionIntensity("undercut",2). actionIntensity("smear",2).
actionIntensity("price_war",3). actionIntensity("takeover",4).
actionSign("poach",pos).  actionSign("undercut",pos). actionSign("smear",pos).
actionSign("price_war",pos). actionSign("takeover",pos).
actionSign("co_market",neg). actionSign("partner",neg).

%% ---- capacity := market share ------------------------------------------
capacity(F,X,0) :- numval(variable(("share",F)), X, 0).
% a firm's market share is ITS OWN resource (blocks self-inflicted
% numeric grounding in the causal chain)
resourceOf(variable(("share",F)), F) :- firm(F).

%% ---- tie := any standing relation on the pair, either direction --------
tieRel("feud"). tieRel("pricewar"). tieRel("allied"). tieRel("talks").
tie(A,B,0) :- holds2(F,A,B,0), tieRel(F).
tie(A,B,0) :- holds2(F,B,A,0), tieRel(F).

%% ---- stanceAt := the rivalry ladder as a number ------------------------
stanceRank("feud",2). stanceRank("pricewar",3).
stanceAt(A,B,R,0) :- holds2(F,A,B,0), stanceRank(F,R).

%% ---- pressureStanding := an open price war is standing pressure --------
pressureStanding(A,B,0) :- holds2("pricewar",A,B,0).

%% ---- conciliation gate: which neg classes are priced -------------------
gateWeight("co_market",5). gateWeight("partner",5).

%% ---- dramaturgy fills --------------------------------------------------
symmetricClass("co_market"). symmetricClass("partner").
% (no sustainedClass, no brokerSymClass in this domain)

%% ---- base-rate rarity (from an imagined trade-press record) ------------
rarity("poach",1). rarity("undercut",2). rarity("smear",2). rarity("price_war",3).
rarity("takeover",5). rarity("co_market",2). rarity("partner",3).

%% ---- the budget pools --------------------------------------------------
inPool(contact,     p_bolt).   inPool(continuity, p_bolt).
inPool(pacing,      p_shape).  inPool(repetition, p_shape).
inPool(motivation,  p_motive).
inPool(selfinterest,p_self).
inPool(novelty,     p_novel).

#program step(t).

%% ---- interface fills at the beat's state -------------------------------
capacity(F,X,t) :- numval(variable(("share",F)), X, t).
tie(A,B,t) :- holds2(F,A,B,t), tieRel(F).
tie(A,B,t) :- holds2(F,B,A,t), tieRel(F).
stanceAt(A,B,R,t) :- holds2(F,A,B,t), stanceRank(F,R).
pressureStanding(A,B,t) :- holds2("pricewar",A,B,t).

% directed := the actor-on-actor projection (all these classes are event2)
directed(N,A,B,t) :- event2(N,A,B,t), firm(A), firm(B).

%% ---- the domain's conciliation driver menu -----------------------------
% a thaw is motivated when the pair already has standing relations, or
% when the mover is small enough to need the alliance (a hurting firm
% has a reason to cooperate). A healthy firm co-marketing with a
% stranger has none -> the engine's thaw_from_nowhere fires.
driven(A,B,t) :- directed(N,A,B,t), actionSign(N,neg), tie(A,B,t-1).
driven(A,B,t) :- directed(N,A,B,t), actionSign(N,neg), capacity(A,X,t-1), X <= 2.

#program check(t).

%% ---- the budget caps (generous; the ordinariness tiebreak still favours
%%      the clean telling) --------------------------------------------------
poolCap(p_bolt,   12,       t) :- query(t).
poolCap(p_shape,  12,       t) :- query(t).
poolCap(p_motive, 10,       t) :- query(t).
poolCap(p_self,   10,       t) :- query(t).
poolCap(p_novel,  8 + 2*t,  t) :- query(t).

%% ---- report vocabulary --------------------------------------------------
%% the elected/named roles, re-exported in task spelling for the narration
%% (@pddl folds the encoding's underscores back to the task's dashes) --
%% the same idiom geopolitics.lp uses for focalCountry
#show protagonistFirm(@pddl(C)) : protagonist(C).
#show antagonistFirm(@pddl(C)) : antagonist(C).
