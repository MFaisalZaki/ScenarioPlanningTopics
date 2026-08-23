%% world.lp -- the table-driven world projection, and shared shapes (v2).
%%
%% NEW in v2 (absorbing v1's shapes.lp). Two jobs:
%%
%% 1. PROJECTION. v1 asked every topic to hand-derive the world
%%    predicates the judgment layers read (tie, stanceAt,
%%    pressureStanding, capacity, resourceOf, directed) from its
%%    fluents. The rules were the same in every topic -- only the
%%    fluent NAMES differed -- so v2 moves the rules here and reads
%%    the names as interface tables (tieRel, ladderRank, pressureMark,
%%    settlingClass, capacityFluent, dyadExempt). A topic that fills
%%    the tables gets the projection for free; one that supplies the
%%    projection predicates directly (any v1 topic) is untouched --
%%    identical derivations are idempotent.
%%
%% 2. SHARED SHAPES. The derived vocabulary several concern modules
%%    and the topic read: the ladder's top rung, pair-contact memory,
%%    serious coercion and the campaign shape, stance motion, the
%%    settlement ledger (pairCalm / quarrelClosed / settledSince), the
%%    live-pressure ledger (liveMark / steppedOver), being pressed,
%%    the derived stakes, and mediation (brokered). No charge, no
%%    objective -- just vocabulary that would otherwise be duplicated
%%    across realism.lp, patterns.lp, drivers.lp and the topic.
%%
%% FIX over v1 (shapes.lp): stance motion is now also published in a
%% direction-normalized form, shiftN/4, with the pair ordered S < T.
%% v1's bad_faith and see_saw templates guarded on S < T against RAW
%% stanceAt direction, so a pair whose stance fluent happened to be
%% stored anti-alphabetically silently escaped both charges. The raw
%% upshift/downshift stay exactly as v1 published them (topics read
%% them); the engine's own templates read shiftN.
%%
%% Reads the interface tables, reification (holds2, event3, involved,
%% numval via the planner) and the interface's directed/actionSign/
%% actionIntensity/motive. Depends on tuning.lp (contact_window,
%% serious_intensity, hostile_rank).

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

%% ---- shared shapes (v1's shapes.lp, verbatim) ---------------------------

% symmetric pair-interaction memory over a short window
interacted(S,T,t) :- involved(S,t), involved(T,t), S != T, agent(S), agent(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-contact_window.

% serious coercion, and the campaign shape: a second serious move on
% the same pair
coerciveBeat(S,T,t) :- directed(C,S,T,t), actionIntensity(C,L),
                       L >= serious_intensity.
campaign(S,T,t) :- coerciveBeat(S,T,t), coerciveBeat(S,T,TT), TT < t.

% ...and the conciliatory register: any sign-neg move on the pair
warmBeat(S,T,t) :- directed(C,S,T,t), actionSign(C,neg).

% stance motion, raw (as v1 published it -- topics read these)...
downshift(S,T,t) :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 < R1.
upshift(S,T,t)   :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 > R1.

% ...and normalized (S < T), which the engine's own shape-of-change
% templates read: motion counts whichever direction the domain stores
% the stance fluent in (the v1 escape, closed)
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

% the pair settled and nothing since reopened the quarrel
reopened(S,T,TS,t) :- pairCalm(S,T,TS), coerciveBeat(S,T,TM), TS < TM, TM < t.
reopened(S,T,TS,t) :- pairCalm(S,T,TS), coerciveBeat(T,S,TM), TS < TM, TM < t.
settledSince(S,T,t) :- pairCalm(S,T,TS), TS < t, not reopened(S,T,TS,t).

%% ---- the live-pressure ledger -------------------------------------------
% a mark that stood through the pair's settling beat and untouched
% since is STEPPED OVER: it no longer reads as live pressure
steppedOver(F,S,T,t) :- pairCalm(S,T,t), holds2(F,S,T,t), pressureMark(F).
steppedOver(F,S,T,t) :- steppedOver(F,S,T,t-1), holds2(F,S,T,t).
liveMark(F,S,T,t)    :- holds2(F,S,T,t), pressureMark(F), not steppedOver(F,S,T,t).

pressureStanding(S,T,t) :- liveMark(_,S,T,t).
pressureStanding(S,T,t) :- stanceAt(S,T,R,t), maxStanceRank(R).

% S is under live pressure from T: T coerced S on stage, T's marks are
% live on S, or the board OPENED with the pair already hostile
pressed(S,T,t) :- coerciveBeat(T,S,TT), TT < t.
pressed(S,T,t) :- liveMark(_,T,S,t-1).
pressed(S,T,t) :- stanceAt(T,S,R,0), R >= hostile_rank.

%% ---- mediation ----------------------------------------------------------
% M brokered the (S,T) pair at t, read off the broker-class table
% (arguments broker, side, side -- the brokerSymClass convention)
brokered(M,S,T,t) :- event3(N,M,S,T,t), brokerSymClass(N).
brokered(M,S,T,t) :- event3(N,M,T,S,t), brokerSymClass(N).
