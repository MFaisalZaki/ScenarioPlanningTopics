%% scenario-engine.lp -- the domain-independent scenario machinery.
%%
%% Sits on the sequential planning base (the driver strips its
%% exactly-one rule; pacing lives here) and reads the world ONLY
%% through interface.lp. No rule in this file names a fluent or an
%% action class of any domain.
%%
%% What lives here:
%%   * generation and pacing: at most one beat per step, silence is
%%     absorbing, no vacuous beats, minimum length, the telling ends
%%     at the active horizon
%%   * the reification schema: occurs/2 unpacked (event1..event4,
%%     eventName, involved, actor), boolean fluents by name
%%     (holds1/holds2), pair-contact memory (interacted)
%%   * the causal chain: written / standingWrite / supports / grounded
%%   * the objective stack: protagonist depth @4 > exchange @3 >
%%     stakes and cast @2 > world breadth @1 > premise parsimony @0 >
%%     ordinariness @-1
%%   * the abduction license mechanism: at most one posit, necessity
%%     via the @0 minimize, the coverage floor (the premise menu and
%%     its rebuttals are the domain's)
%%   * the budget schema: implausibility/4 summed per pool against
%%     the domain's declared caps
%%   * the generic realism templates, by family:
%%       contact      bolt            a serious move between strangers
%%       pacing       ladder_jump     a top-rung move with no prelude
%%                    bad_faith       stance down-and-back-up in a
%%                                    window, via quiet moves
%%                    see_saw         a pair's stance reversing
%%                                    direction a second time
%%                    drift_glut      net stance drift beyond the
%%                                    record's own churn
%%       repetition   stutter/retold  dramaturgy: reruns read staged
%%       continuity   loose_thread    dramaturgy: each thread-start
%%                                    past the first pays
%%       motivation   thaw_from_nowhere   conciliation with no driver
%%       selfinterest kick_when_down  a grave move on a ruined target
%%                    own_goal        moving the world against your
%%                                    own stake
%%
%% Every threshold below is a #const: the form is generic, the right
%% value is the domain's to tune (-c w_bolt=6, etc.).

#const min_len          = 3.   % fewest told beats a story may have
#const contact_window   = 3.   % pair-contact memory, in beats
#const serious_intensity = 2.  % "serious" coercion: campaigns, clash
#const grave_intensity  = 3.   % "grave": kicking a ruined target
#const capacity_floor   = 0.   % "ruined" means capacity at or below
#const stake_unit       = 5.   % own_goal charges |stake|/stake_unit
#const premise_floor    = 2.   % beats a posited premise must carry
#const bad_faith_window = 3.   % beats within which down-then-up pays
#const w_bolt           = 8.
#const w_ladder_jump    = 5.
#const w_bad_faith      = 5.
#const w_see_saw        = 4.
#const w_stutter        = 2.
#const w_retold         = 4.
#const w_loose_thread   = 4.
#const w_kick           = 5.
#const w_unlisted       = 3.   % a class the rarity table forgot

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

holds1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
holds2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).

% numeric reads, for the causal chain: which numeric variables an
% action's guards lean on
readsNumeric(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
readsNumeric(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

% the ladder's top rung, from the interface's own facts
maxIntensity(M) :- M = #max{ L : actionIntensity(_,L) }, actionIntensity(_,M).

% the rarity table's coverage (novelty family)
rarityListed(N) :- rarity(N,_).

% the abduction license: at most one premise from the domain's menu;
% parsimony doubling as the necessity gate -- above the ordinariness
% tiebreak, below the story tiers, so an idle premise is never stated
% and a premise-free story that matches the story tiers always wins
0 { posit(A) : candidatePremise(A) } 1.
#minimize { 1@0,A : posit(A) }.
#show assumption(A) : posit(A).

#show occurs/2.
#show implausibility/4.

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

% symmetric pair-interaction memory over a short window
interacted(S,T,t) :- involved(S,t), involved(T,t), S != T, agent(S), agent(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-contact_window.

% the causal chain: T1 wrote (V, Val) and nothing has touched V since
% -- as of t, T1's mark still stands; the beat at t is grounded when
% it reads a standing mark or leans on a resource an earlier beat
% moved
written(V,t)     :- caused(V,_,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0.
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).
% a numeric read grounds the beat on the earlier beat that moved it --
% EXCEPT a SELF-INFLICTED one: a repeat actor reading its OWN resource
% (a capacity gate) after it earlier spent that same resource is leaning
% on a self-attribute, not answering an earlier beat. The cross-actor
% case is kept -- surrendering because ANOTHER's sanctions ruined you
% still grounds, since the mover and the reader differ. resourceOf/2
% (which numeric variable is whose) is the domain's; absent it, nothing
% is excluded and the chain behaves as before.
selfInflictedNumeric(V,T1,t) :- actor(C,t), actor(C,T1), resourceOf(V,C).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t,
                  not selfInflictedNumeric(V,T1,t).
grounded(t)    :- supports(_,t).

% one beat per step at most; the driver strips the base encoding's
% exactly-one rule expecting the pacing choice to live here
{occurs(Action, t) : action(Action)} 1.
acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% no vacuous steps: a beat must move the world -- some fluent flips or
% a number moves; without this a beat can retell a standing fact as
% news
beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1).
beatMoved(t) :- occurs(A,t), numEffect(A,_,D), D != 0.
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

% story shape: silence is absorbing
:- acted(t), stopped(t-1), t > 1.

% --- shared shapes over the interface ------------------------------------

% serious coercion, and the campaign shape: a second serious move on
% the same pair
coerciveBeat(S,T,t) :- directed(C,S,T,t), actionIntensity(C,L),
                       L >= serious_intensity.
campaign(S,T,t) :- coerciveBeat(S,T,t), coerciveBeat(S,T,TT), TT < t.

% stance motion, where the domain ranks the pair's standing relation
downshift(S,T,t) :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 < R1.
upshift(S,T,t)   :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 > R1.

% --- contact: no bolts from the blue --------------------------------------
implausibility(contact, bolt(C,S,T), t, w_bolt) :-
    directed(C,S,T,t), actionSign(C,pos), actionIntensity(C,L), L >= 1,
    not tie(S,T,t-1), not recentlyInteracted(S,T,t).

% --- pacing: escalation moves like a ladder --------------------------------
% a top-rung move with no prelude: no earlier serious beat on the
% pair and no standing pressure (open hostilities, forces massed,
% a squeeze in force -- the domain's pressureStanding)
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
    upshift(S,T,t), downshift(S,T,TT), TT >= t-bad_faith_window, TT < t,
    S < T, not loudBeat(S,T,t).

% --- repetition: dramaturgy -----------------------------------------------
% the same action twice in a row
repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(repetition, stutter(N), t, w_stutter) :-
    repeatedAction(t), eventName(N,t), not sustainedClass(N).

% retelling: the same event class on the same principals anywhere in
% the telling reads staged -- repetition also trivially self-grounds
% the causal chain, so it must not be cheap
implausibility(repetition, retold(N,A), t, w_retold) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    event2(N,A,B,t), event2(N,A,B,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    event3(N,A,B,_,t), event3(N,A,B,_,TT), TT < t, not sustainedClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    event4(N,A,B,_,_,t), event4(N,A,B,_,_,TT), TT < t, not sustainedClass(N).

% ...and direction-blind for the classes whose telling is symmetric:
% the argument-swapped rerun is the same beat
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    event2(N,A,B,t), event2(N,B,A,TT), TT < t, symmetricClass(N).
implausibility(repetition, retold(N,A,B), t, w_retold) :-
    event3(N,A,B,_,t), event3(N,B,A,_,TT), TT < t, symmetricClass(N).
% the brokered pair swaps the same way under the same broker
implausibility(repetition, retold(N,M,S,T), t, w_retold) :-
    event3(N,M,S,T,t), event3(N,M,T,S,TT), TT < t, brokerSymClass(N).

% --- motivation: conciliation needs a reason -------------------------------
% the gate: a sign-neg act the domain prices (gateWeight) pays unless
% the domain found a driver (driven/3 -- its menu, or a posited
% premise). WHY a beat is driven stays the domain's ledger.
implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).

% a beat this family did not price is motive-driven: motivation
% propagates along the chain (domains cite motiveDriven told beats
% as drivers), and it looks strictly backwards, so the recursion
% through negation is stratified by time
motiveDriven(t) :- acted(t), not motivePriced(t).
motivePriced(t) :- implausibility(motivation,R,t,W).

% --- selfinterest: actors act in their own interest ------------------------
implausibility(selfinterest, kick_when_down(C,S,T), t, w_kick) :-
    directed(C,S,T,t), actionIntensity(C,L), L >= grave_intensity,
    capacity(T,X,t-1), X <= capacity_floor.

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat -- charge whoever moves the world against
% their own stake, proportional to the stake
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t).
implausibility(selfinterest, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W), WW = |W|/stake_unit.

% --- novelty: how rare is this kind of event? ------------------------------
implausibility(novelty, base_rate(N), t, W)          :- eventName(N,t), rarity(N,W).
implausibility(novelty, unlisted(N),  t, w_unlisted) :- eventName(N,t), not rarityListed(N).

% --- the abduction ledger ---------------------------------------------------
% coverage bookkeeping: the beats the premise directly licenses
% (gross, not net of the record)
carried(A,t) :- premiseDriver(_,_,A,t).

% --- the chain and the roles -------------------------------------------------
% the chain: the domain's ledger supplies the narrative edges (a
% driver citing the told beat it answers); the mechanical edge is the
% causal chain -- the beat reads a standing mark an earlier beat left
chainEdge(TT,t) :- supports(TT,t).

% chain depth, downward closed: every beat is a chain of one, and a
% beat one edge past a depth-D beat runs D+1 deep (edges point
% strictly backward in time, so the recursion is stratified)
depth(t,1)   :- acted(t).
depth(t,D+1) :- chainEdge(TT,t), depth(TT,D).

% the beats that bid: the protagonist stands anywhere in the beat
protagBeat(t) :- involved(F,t), protagonist(F).

% the spine: any told beat on the protagonist-antagonist pair, either
% direction; and the clash: an antagonist moves seriously against the
% protagonist
spineBeat(t) :- directed(_,F,A,t), protagonist(F), antagonist(A).
spineBeat(t) :- directed(_,A,F,t), protagonist(F), antagonist(A).
roleClash(A,t) :- directed(N,A,F,t), antagonist(A), protagonist(F),
                  actionIntensity(N,L), L >= serious_intensity.

%% ========================================================================
#program check(t).

:- query(t), not acted(min_len).

% the telling ends at the ACTIVE horizon: the driver grounds several
% check horizons at once (incremental deepening), and a beat beyond
% the queried horizon would escape every family's judgment
:- query(t), occurs(_,TT), TT > t.

% --- the objective stack -----------------------------------------------------

% stakes: first serve what the cast is playing for -- each actor's
% motive score of the closing state
#maximize { W@2,C,V : query(t), motive(C,V,W), W > 0, holds(V,value(V,true),t) ;
           -W@2,C,V : query(t), motive(C,V,W), W < 0, not holds(V,value(V,true),t) }.

% breadth: among equally-motivated stories prefer the one that leaves
% the most of the world changed (quantifies over ALL dyadic fluents
% via the reification schema, never by name)
relationShifted(R,S,T) :- query(t), holds2(R,S,T,t), not holds2(R,S,T,0).
relationShifted(R,S,T) :- query(t), holds2(R,S,T,0), not holds2(R,S,T,t).
#maximize { 1@1,R,S,T : relationShifted(R,S,T) }.

% the cast: an actor is IN the story when it acts in a beat the plot
% runs through; participation, not presence -- the bid pays only for
% acting WITH a counterpart (a directed beat)
inPlot(TT)    :- query(t), grounded(TT).
inPlot(TT)    :- query(t), supports(TT,_).
castMember(C) :- query(t), directed(_,C,_,TT), inPlot(TT).
#maximize { 8@2,C : castMember(C) }.

% the ordinariness tiebreak, at the very bottom of the stack -- below
% even premise parsimony at @0, so a premise can never be stated just
% to buy polish: among stories the tiers above have tied, prefer the
% one that spends the least implausibility
#minimize { W@-1,F,R,TT : implausibility(F,R,TT,W) }.

% --- the budget schema --------------------------------------------------------
% one hard cap per pool the domain declares; families never trade off
% across pools. F rides in the tuple so pooling can never merge
% charges that were distinct within a family.
:- query(t), poolCap(P,B,t),
   #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > B.

% --- continuity: a story is one telling, not an anthology ---------------------
% every beat either follows from an earlier beat's consequences
% (grounded) or starts a new thread; the opener is free, every
% further thread-start pays
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
implausibility(continuity, loose_thread(TT), TT, w_loose_thread) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.

% --- pacing, judged whole -------------------------------------------------------
% net drift: a story may drift, net, only about as far as the
% record's own churn admits
pairCount(P) :- query(t), P = #count{ S,T : agent(S), agent(T), S != T }.
downshiftCount(D) :- query(t), D = #count{ S,T,TT : downshift(S,T,TT) }.
upshiftCount(U)   :- query(t), U = #count{ S,T,TT : upshift(S,T,TT) }.
implausibility(pacing, drift_glut, t, (N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, N > A.

% the see-saw, spacing-immune: one direction reversal is a story arc;
% every further reversal on the same pair pays wherever it lands
shiftAt(S,T,TT,up)   :- query(t), upshift(S,T,TT),   S < T.
shiftAt(S,T,TT,down) :- query(t), downshift(S,T,TT), S < T.
shiftBetween(S,T,T1,T2) :- shiftAt(S,T,T1,_), shiftAt(S,T,T2,_),
                           shiftAt(S,T,TM,_), T1 < TM, TM < T2.
reversal(S,T,T2) :- shiftAt(S,T,T1,D1), shiftAt(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(pacing, see_saw(S,T), TT, w_see_saw) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.

% --- the abduction coverage floor ----------------------------------------------
% the ad-hocness bar: the premise shows in the telling premise_floor
% times or more, or is not stated at all
:- query(t), posit(A), #count{ TT : carried(A,TT) } < premise_floor.

% --- the role objectives ---------------------------------------------------------

% the protagonist question outranks the stack: the DEEPEST telling
% wins -- each protagonist beat bids once per rung of its chain, so
% depth pays quadratically and scatter pays linearly
protagDepth(TT,D) :- query(t), protagBeat(TT), depth(TT,D).
#maximize { 1@4,TT,D : protagDepth(TT,D) }.

% breadth, demoted to the world tier: among equally deep tellings,
% still prefer the window that moved more counterparts
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,F,B),
                       agent(B), B != F.
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,B,F),
                       agent(B), B != F.
#maximize { 1@1,B : protagonistMoved(B) }.

deepestChain(D) :- protagDepth(_,D), not protagDepth(_,D+1).
#show protagonistMoved/1.
#show deepestChain/1.

% every holder of the opposition role must oppose: at least one
% serious clash the domain does not dismiss (a bystander is not a
% role)
hasClash(A) :- roleClash(A,TT), not dismissedClash(A,TT).
:- query(t), antagonist(A), not hasClash(A).

% the dynamics: an EXCHANGE, not a monologue -- a spine beat scores
% only when the pair also carries a beat the other way; and each
% antagonist so engaged bids once, worth several exchanges, so a
% second contested front outbids one front dug deeper
spineBeatFrom(A,B,T) :- directed(_,A,B,T), protagonist(A), antagonist(B).
spineBeatFrom(A,B,T) :- directed(_,A,B,T), antagonist(A), protagonist(B).
answeredSpine(T) :- spineBeatFrom(A,B,T), spineBeatFrom(B,A,T2).
#maximize { 1@3,T : answeredSpine(T) }.
engagedAntagonist(A) :- antagonist(A), protagonist(F),
                        spineBeatFrom(F,A,_), spineBeatFrom(A,F,_).
#maximize { 4@3,A : engagedAntagonist(A) }.

#show spineBeat/1.
#show answeredSpine/1.

%% ========================================================================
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
    (focalCountry/antagonistCountry) go out through @pddl, so the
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
