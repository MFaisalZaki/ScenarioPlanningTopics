%% generate.lp -- core engine: event generation, shared vocabulary,
%% and the optimization objectives.
%%
%% Run: clingo src/encodings/*.lp TASK.lp   (python-enabled clingo)
%%
%% This file provides:
%%   * generation: at most one action per step, no gaps once the
%%     story stops, and every beat must actually change the world
%%   * shared projections the family files read:
%%       event1..event4          occurs/2 unpacked into name + args
%%       eventName, involved, actor, dyad (actor->target beats)
%%       holds1/holds2           true boolean fluents, by name
%%       economy                 numeric economy level per country
%%       interacted / recentlyInteracted   pair-contact memory
%%   * the causal chain (written/standingWrite/supports/grounded):
%%     which earlier beat each beat follows from
%%   * stake vocabulary from the driver's motive/3 facts:
%%       affiliativeStake(S,T)   S wants good relations with T
%%       adversarialStake(S,T)   S has a reason to pressure T
%%   * the objectives: motives served and cast size at @2, world
%%     breadth at @1, premise parsimony at @0 (assume.lp — doubling
%%     as the necessity gate), least total implausibility as the
%%     @-1 tiebreak
%%
%% Realism itself lives in the family files. Each one derives
%% implausibility(Family, Reason, T, Weight) verdicts and caps their
%% sum with its own hard budget (loosen with -c b_freq=30 etc.);
%% families never trade off against each other:
%%   freq      is this kind of event rare in the record?
%%   coher     no unprovoked hostility
%%   rational  actors act in their own interest
%%   dynam     escalation moves like a ladder, not leaps
%%   doctrine  IR-theory priors (ripeness, audience costs, ...)
%%   motive    conciliation needs a reason
%% Optional: --sign-def=rnd --seed=7 varies which scenario you get.

#const min_len    = 3.

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

country(C) :- has(C, type("country")).

holds1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
holds2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).
economy(C,X,0) :- numval(variable(("economy",C)), X, 0).

% schemas whose first two arguments are not an (actor, target) country pair
dyadExempt("mediate"). dyadExempt("mediate_conflict"). dyadExempt("divert").

% numeric reads, for the causal chain: which numeric variables an
% action's guards lean on
readsNumeric(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
readsNumeric(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

% the window's directed stakes (driver motive/3 facts): what each
% country is playing for (W > 0) or against (W < 0), on compiled
% world variables. Absent in standalone runs — every rule reading
% them just goes quiet.
#defined motive/3.

% affiliative stakes: a positive motive on these fluents reads
% "S wants good relations with T" — coercing T attacks the very
% relationship S is playing for
tieFluent("partners"). tieFluent("allied").
affiliativeStake(S,T) :- motive(S, variable((F, S, T)), W), tieFluent(F), W > 0.
affiliativeStake(S,T) :- motive(S, variable((F, T, S)), W), tieFluent(F), W > 0.

% adversarial stakes: a reason S might coerce T — S plays against
% some state touching T, or for a non-affiliative claim on T
adversarialStake(S,T) :- motive(S, variable((_, T, _)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((_, _, T)), W), W < 0, country(T).
adversarialStake(S,T) :- motive(S, variable((F, S, T)), W), W > 0, not tieFluent(F).
adversarialStake(S,T) :- motive(S, variable((_, T)), W), W > 0, country(T).

% escalation-ladder level per event class (unlisted = 0) — driver
% facts, from the LADDER_LEVEL table (cameo_scenario_generator.py),
% like observable/3
#defined escalationLevel/2.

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

dyad(N,S,T,t) :- event2(N,S,T,t), country(S), country(T), not dyadExempt(N).
dyad(N,S,T,t) :- event3(N,S,T,X,t), country(S), country(T), not dyadExempt(N).
dyad("join_war",X,S,t) :- event4("join_war",X,S,T,P,t).

holds1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
holds2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).
economy(C,X,t) :- numval(variable(("economy",C)), X, t).

% symmetric pair-interaction memory over a 3-beat window
interacted(S,T,t)   :- involved(S,t), involved(T,t), S != T, country(S), country(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-3.

% the causal chain (v1 focal.lp's supports in miniature): T1 wrote
% (V, Val) and nothing has touched V since — as of t, T1's mark still
% stands; the beat at t is grounded when it reads a standing mark or
% leans on a resource an earlier beat moved
written(V,t)     :- caused(V,_,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0.
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t.
grounded(t)    :- supports(_,t).

% one beat per step at most; the driver strips the base encoding's
% exactly-one rule expecting the pacing choice to live here
{occurs(Action, t) : action(Action)} 1.
acted(t)   :- occurs(_, t).
stopped(t) :- not acted(t).

% no vacuous steps: a beat must move the world — some fluent flips or
% a number moves. v1 soundness.lp's check, which the domain's own
% guards are calibrated against ("the no-vacuous-steps check forbids
% re-summiting/re-forging/re-pressing"); without it a beat can retell
% a standing fact as news
beatMoved(t) :- caused(V,Val,t), not holds(V,Val,t-1).
beatMoved(t) :- occurs(A,t), numEffect(A,_,D), D != 0.
beatMoved(t) :- occurs(A,t), numAssign(A,V,K), not holds(V,value(V,K),t-1).
:- acted(t), not beatMoved(t).

% story shape: silence is absorbing
:- acted(t), stopped(t-1), t > 1.

% the initiator of each beat, by the first-parameter convention the
% news scoring shares (population groups initiate protests): the
% rational family's own-goal charge and the cast objective both key
% on it
actor(A,t) :- event1(_,A,t).       actor(A,t) :- event2(_,A,_,t).
actor(A,t) :- event3(_,A,_,_,t).   actor(A,t) :- event4(_,A,_,_,_,t).

% the relief templates' truth condition, shown for the renderer: the
% street actually stood discontented when the package lifted —
% deleting an absent fluent settles nothing, and the telling must
% not claim it did
moodSettled(t) :- event3("deescalate_relief",S,T,P,t),
                  holds2("discontent",P,T,t-1).
moodSettled(t) :- event3("lift_sanctions",S,T,P,t),
                  holds2("discontent",P,T,t-1).
#show moodSettled/1.

%% ========================================================================
#program check(t).

:- query(t), not acted(min_len).

% the telling ends at the ACTIVE horizon: the driver grounds several
% check horizons at once (incremental deepening — outcome() raises
% the query externals stage by stage), and a beat beyond the queried
% horizon would escape every family's judgment
:- query(t), occurs(_,TT), TT > t.

% the standing objective, motives on top: first serve the stakes the
% cast is playing for — each country's motive score of the closing
% state — and only then breadth: among equally-motivated stories
% prefer the one that leaves the most of the world changed
#maximize { W@2,C,V : query(t), motive(C,V,W), W > 0, holds(V,value(V,true),t) ;
           -W@2,C,V : query(t), motive(C,V,W), W < 0, not holds(V,value(V,true),t) }.
relationShifted(R,S,T) :- query(t), holds2(R,S,T,t), not holds2(R,S,T,0).
relationShifted(R,S,T) :- query(t), holds2(R,S,T,0), not holds2(R,S,T,t).
#maximize { 1@1,R,S,T : relationShifted(R,S,T) }.

% the cast: a country is IN the story when it acts in a beat the plot
% runs through — one that follows from an earlier beat's consequences
% (grounded) or that a later beat leans on (supports). A disconnected
% cameo earns nothing, so widening the cast means widening the chain.
% Bid at the MOTIVE tier, worth a bit less than the smallest stake:
% below @2 the cast could never outbid a single stake point, and the
% motive-optimal telling for a quiet board is a three-hander forever.
% PARTICIPATION, not presence: the bid pays only for acting WITH a
% counterpart (a dyadic beat) — presence paid recover-and-crackdown
% cameos, the cheapest connected acts, and every eval found a cast
% member whose whole part was tending its own garden on stage
inPlot(TT)    :- query(t), grounded(TT).
inPlot(TT)    :- query(t), supports(TT,_).
castMember(C) :- query(t), dyad(_,C,_,TT), inPlot(TT).
#maximize { 8@2,C : castMember(C) }.

% ...and the ORDINARINESS TIEBREAK, at the very bottom of the stack
% — below even assume.lp's premise parsimony at @0, so a premise can
% never be stated just to buy polish: among stories the question
% tiers above have tied, prefer the one that spends the least
% implausibility. The budgets stay the law and this must never trade
% coverage for blandness (hence strictly below breadth) — it exists
% because a budget alone leaves the solver INDIFFERENT between an
% ordinary telling and a bizarre-but-admissible one that reach the
% same objectives: a superpower's concession and a consultation both
% opened the same channel, and nothing preferred the cheaper story
#minimize { W@-1,F,R,TT : implausibility(F,R,TT,W) }.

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
