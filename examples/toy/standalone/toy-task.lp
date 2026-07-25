%% toy-task.lp -- a hand-authored plasp-style task in a domain unrelated
%% to geopolitics: competitive product launches between three firms.
%% Firms are the principals; market/PR moves are the actions; market
%% share is a numeric resource; rivalries/partnerships are the standing
%% relations. This is the SAME reification schema the compiler emits for
%% geopolitics (action/precondition/postcondition/numEffect/initialState),
%% so the planner encoding + the polyscene encodings read it unchanged.

#const horizon = 5.

has(constant("acme"),   type("firm")).
has(constant("globex"), type("firm")).
has(constant("hooli"),  type("firm")).

% fluent (variable) declarations -- the engine's closed-world completion
% ranges over these to set the unmentioned pair-relations false at t=0
variable(variable(("feud",A,B)))    :- has(A,type("firm")), has(B,type("firm")), A!=B.
variable(variable(("pricewar",A,B))) :- has(A,type("firm")), has(B,type("firm")), A!=B.
variable(variable(("allied",A,B)))   :- has(A,type("firm")), has(B,type("firm")), A!=B.
variable(variable(("talks",A,B)))    :- has(A,type("firm")), has(B,type("firm")), A!=B.
numVariable(variable(("share",F)))   :- has(F,type("firm")).

% initial state: acme and globex are established rivals (a standing
% feud); hooli is a newcomer -- a stranger to both. Market shares set.
initialState(variable(("feud",constant("acme"),constant("globex"))),
             value(variable(("feud",constant("acme"),constant("globex"))), true)).
initialState(variable(("feud",constant("globex"),constant("acme"))),
             value(variable(("feud",constant("globex"),constant("acme"))), true)).
initialState(variable(("share",constant("acme"))),   value(variable(("share",constant("acme"))),   6)).
initialState(variable(("share",constant("globex"))), value(variable(("share",constant("globex"))), 5)).
initialState(variable(("share",constant("hooli"))),  value(variable(("share",constant("hooli"))),  2)).

% a couple of end-state stakes (motive/3 is domain-neutral in form)
motive(constant("acme"),   variable(("allied",constant("acme"),constant("hooli"))),  4).
motive(constant("globex"), variable(("feud",constant("globex"),constant("acme"))),   3).

%% --- action schemas (firm A acts on firm B) -----------------------------
% coercive market/PR moves (the positive intensity ladder)
action(action(("poach",A,B)))     :- has(A,type("firm")), has(B,type("firm")), A!=B.
action(action(("undercut",A,B)))  :- has(A,type("firm")), has(B,type("firm")), A!=B.
action(action(("smear",A,B)))     :- has(A,type("firm")), has(B,type("firm")), A!=B.
action(action(("price_war",A,B))) :- has(A,type("firm")), has(B,type("firm")), A!=B.
action(action(("takeover",A,B)))  :- has(A,type("firm")), has(B,type("firm")), A!=B.
% conciliatory moves (the negative half)
action(action(("co_market",A,B))) :- has(A,type("firm")), has(B,type("firm")), A!=B.
action(action(("partner",A,B)))   :- has(A,type("firm")), has(B,type("firm")), A!=B.

%% --- effects ------------------------------------------------------------
% poach staff: costs the rival a point of share, no relation (L1)
numEffect(action(("poach",A,B)), variable(("share",B)), -1) :- action(action(("poach",A,B))).
% undercut / smear: open a feud, cost the rival a point (repeatable, so
% the same move twice running is a genuine non-vacuous beat -> stutter).
% The rungs feud and pricewar are MUTUALLY EXCLUSIVE: opening a feud
% clears any standing price war, so stanceAt stays single-valued (a pair
% sits on exactly one rung -- the engine's downshift/upshift assume it)
postcondition(action(("undercut",A,B)), effect(unconditional),
    variable(("feud",A,B)), value(variable(("feud",A,B)),true)) :- action(action(("undercut",A,B))).
postcondition(action(("undercut",A,B)), effect(unconditional),
    variable(("pricewar",A,B)), value(variable(("pricewar",A,B)),false)) :- action(action(("undercut",A,B))).
numEffect(action(("undercut",A,B)), variable(("share",B)), -1) :- action(action(("undercut",A,B))).
postcondition(action(("smear",A,B)), effect(unconditional),
    variable(("feud",A,B)), value(variable(("feud",A,B)),true)) :- action(action(("smear",A,B))).
postcondition(action(("smear",A,B)), effect(unconditional),
    variable(("pricewar",A,B)), value(variable(("pricewar",A,B)),false)) :- action(action(("smear",A,B))).
numEffect(action(("smear",A,B)), variable(("share",B)), -1) :- action(action(("smear",A,B))).
% price war: needs an existing feud (so it GROUNDS on the earlier beat),
% opens an open price war and CLOSES the feud rung, costs a point (L3)
precondition(action(("price_war",A,B)), variable(("feud",A,B)), value(variable(("feud",A,B)),true))
    :- action(action(("price_war",A,B))).
postcondition(action(("price_war",A,B)), effect(unconditional),
    variable(("pricewar",A,B)), value(variable(("pricewar",A,B)),true)) :- action(action(("price_war",A,B))).
postcondition(action(("price_war",A,B)), effect(unconditional),
    variable(("feud",A,B)), value(variable(("feud",A,B)),false)) :- action(action(("price_war",A,B))).
numEffect(action(("price_war",A,B)), variable(("share",B)), -1) :- action(action(("price_war",A,B))).
% hostile takeover: the top rung, and DELIBERATELY precondition-free, so
% it can be launched cold -> the engine's ladder_jump template must fire
postcondition(action(("takeover",A,B)), effect(unconditional),
    variable(("pricewar",A,B)), value(variable(("pricewar",A,B)),true)) :- action(action(("takeover",A,B))).
postcondition(action(("takeover",A,B)), effect(unconditional),
    variable(("feud",A,B)), value(variable(("feud",A,B)),false)) :- action(action(("takeover",A,B))).
numEffect(action(("takeover",A,B)), variable(("share",B)), -2) :- action(action(("takeover",A,B))).
% co-marketing: a joint campaign opens talks both ways and lifts both shares
postcondition(action(("co_market",A,B)), effect(unconditional),
    variable(("talks",A,B)), value(variable(("talks",A,B)),true)) :- action(action(("co_market",A,B))).
postcondition(action(("co_market",A,B)), effect(unconditional),
    variable(("talks",B,A)), value(variable(("talks",B,A)),true)) :- action(action(("co_market",A,B))).
numEffect(action(("co_market",A,B)), variable(("share",A)), 1) :- action(action(("co_market",A,B))).
numEffect(action(("co_market",A,B)), variable(("share",B)), 1) :- action(action(("co_market",A,B))).
% form a partnership: an alliance both ways
postcondition(action(("partner",A,B)), effect(unconditional),
    variable(("allied",A,B)), value(variable(("allied",A,B)),true)) :- action(action(("partner",A,B))).
postcondition(action(("partner",A,B)), effect(unconditional),
    variable(("allied",B,A)), value(variable(("allied",B,A)),true)) :- action(action(("partner",A,B))).
