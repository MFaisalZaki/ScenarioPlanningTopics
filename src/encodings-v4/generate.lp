%% generate.lp -- minimal PLAUSIBLE single-scenario generation for a
%% plasp-style task. Self-contained: generation + plausibility criteria.
%%
%%   clingo generate.lp TASK.lp                  (clingo binary with python)
%%   python3 run.py generate.lp TASK.lp          (pip-only setups)
%%
%% Plausibility = five criterion families reified as implaus(Fam,Why,T,W),
%% each capped by a hard per-family budget (defaults are tight; loosen with
%% -c b_freq=30 etc.). Families never trade off against each other.
%%   freq      base-rate rarity of event classes
%%   coher     no bolts from the blue (unmotivated hostility)
%%   rational  actor consistency
%%   dynam     escalation shape (no ladder jumps, flip-flops, broken truces)
%%   doctrine  IR-theory priors (ripeness, audience costs, abandonment)
%% Optional: --sign-def=rnd --seed=7 to vary which scenario you get.

#const min_len    = 3.
#const b_freq     = 6.   % base; the freq cap scales with the telling:
                         % b_freq + 2 per beat-week (an 8-week window
                         % admits more eventfulness than a 3-week one)
#const b_coher    = 6.
#const b_rational = 6.
#const b_dynam    = 8.
#const b_doctrine = 8.

%% ========================================================================
#program base.

% closed-world completion: compiled inits list only true atoms, but
% preconditions need explicit false values
holds(V, value(V,false), 0) :-
    variable(V), not initialState(V, value(V,true)), not numVariable(V).

country(C) :- has(C, type("country")).

h1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
h2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).
econ(C,X,0) :- numval(variable(("economy",C)), X, 0).

% schemas whose first two arguments are not an (actor, target) country pair
dyad_exempt("mediate"). dyad_exempt("mediate_conflict"). dyad_exempt("divert").

% numeric reads, for the causal chain: which numeric variables an
% action's guards lean on
numReads(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
numReads(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

% the window's directed stakes (driver motive/3 facts): what each
% country is playing for (W > 0) or against (W < 0), on compiled
% world variables. Absent in standalone runs — every rule reading
% them just goes quiet.
#defined motive/3.

% affiliative stakes: a positive motive on these fluents reads
% "S wants good relations with T" — coercing T attacks the very
% relationship S is playing for
stakeTie("partners"). stakeTie("allied").
stakeWith(S,T) :- motive(S, variable((F, S, T)), W), stakeTie(F), W > 0.
stakeWith(S,T) :- motive(S, variable((F, T, S)), W), stakeTie(F), W > 0.

% adversarial stakes: a reason S might coerce T — S plays against
% some state touching T, or for a non-affiliative claim on T
advStake(S,T) :- motive(S, variable((_, T, _)), W), W < 0, country(T).
advStake(S,T) :- motive(S, variable((_, _, T)), W), W < 0, country(T).
advStake(S,T) :- motive(S, variable((F, S, T)), W), W > 0, not stakeTie(F).
advStake(S,T) :- motive(S, variable((_, T)), W), W > 0, country(T).

% the relation ladder's rungs, for drift tracking
lrank("neutral",0). lrank("tense",1). lrank("hostile",2). lrank("in_conflict",3).

% escalation-ladder level per event class (unlisted = 0) — driver
% facts, from the LADDER_LEVEL table (cameo_scenario_generator.py),
% like observable/3
#defined lvlf/2.

% frequency cost = base-rate rarity of the event class, derived from
% the record itself: the driver counts each CAMEO root's observed
% volume over the walked history and dumps rootRate(R, W) — the
% commonest root costs 1, every halving of the record costs one more,
% capped at 8 — joined per event class through the news-feed table
% (observable/3). sev/2 adds the fine structure the root data cannot
% see: a coup and a street protest are both root 14, an occupation
% and a skirmish both root 19. Standalone runs without driver facts
% price every beat at the flat unlisted default instead.
#defined rootRate/2.
#defined observable/3.
#defined sev/2.          % driver facts, from the SEVERITY table
fwf(N, W+D) :- observable(N, R, _), rootRate(R, W), sev(N, D).
fwf(N, W)   :- observable(N, R, _), rootRate(R, W), not sev(N, _).

% the table is total over the live domain; an event class it does not
% place pays a default rate — unlisted means "forgot", never "free"
fwf_listed(N) :- fwf(N,_).

#show occurs/2.
#show implaus/4.

%% ========================================================================
#program step(t).

% baseical projections (@base strips compiled _N variant suffixes)
occ1(@base(N),A,t)       :- occurs(action((N,A)), t).
occ2(@base(N),A,B,t)     :- occurs(action((N,A,B)), t).
occ3(@base(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
occ4(@base(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

beatname(N,t) :- occ1(N,_,t).
beatname(N,t) :- occ2(N,_,_,t).
beatname(N,t) :- occ3(N,_,_,_,t).
beatname(N,t) :- occ4(N,_,_,_,_,t).

involved(A,t) :- occ1(_,A,t).
involved(A,t) :- occ2(_,A,_,t).     involved(B,t) :- occ2(_,_,B,t).
involved(A,t) :- occ3(_,A,_,_,t).   involved(B,t) :- occ3(_,_,B,_,t).
involved(C,t) :- occ3(_,_,_,C,t).
involved(A,t) :- occ4(_,A,_,_,_,t). involved(B,t) :- occ4(_,_,B,_,_,t).
involved(C,t) :- occ4(_,_,_,C,_,t). involved(D,t) :- occ4(_,_,_,_,D,t).

dyad(N,S,T,t) :- occ2(N,S,T,t), country(S), country(T), not dyad_exempt(N).
dyad(N,S,T,t) :- occ3(N,S,T,X,t), country(S), country(T), not dyad_exempt(N).
dyad("join_war",X,S,t) :- occ4("join_war",X,S,T,P,t).

h1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
h2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).
econ(C,X,t) :- numval(variable(("economy",C)), X, t).

% symmetric pair-interaction memory over a 3-beat window
touch(S,T,t)   :- involved(S,t), involved(T,t), S != T, country(S), country(T).
recentb(S,T,t) :- touch(S,T,TT), TT < t, TT >= t-3.

% the causal chain (v1 focal.lp's supports in miniature): T1 wrote
% (V, Val) and nothing has touched V since — as of t, T1's mark still
% stands; the beat at t is grounded when it reads a standing mark or
% leans on a resource an earlier beat moved
causedAny(V,t)     :- caused(V,_,t), not numVariable(V).
writer(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
writer(V,Val,T1,t) :- writer(V,Val,T1,t-1), not causedAny(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), writer(V,Val,T1,t-1).
numWrote(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0.
numWrote(V,t)  :- occurs(A,t), numAssign(A,V,_).
supports(T1,t) :- occurs(A,t), numReads(A,V), numWrote(V,T1), T1 < t.
grounded(t)    :- supports(_,t).

% ladder motion, for the net-drift gate (levelAt at 0 comes from the
% same h2 projection of the init)
levelAt(S,T,L,t) :- h2(L,S,T,t), lrank(L,_).
levelAt(S,T,L,0) :- h2(L,S,T,0), lrank(L,_).
downshift(S,T,t) :- levelAt(S,T,L1,t-1), levelAt(S,T,L2,t),
                    lrank(L1,R1), lrank(L2,R2), R2 < R1.
upshift(S,T,t)   :- levelAt(S,T,L1,t-1), levelAt(S,T,L2,t),
                    lrank(L1,R1), lrank(L2,R2), R2 > R1.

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

%% ---- freq: base rates --------------------------------------------------
implaus(freq, base_rate(N), t, W) :- beatname(N,t), fwf(N,W).
implaus(freq, unlisted(N),  t, 3) :- beatname(N,t), not fwf_listed(N).

%% ---- coher: no bolts from the blue ------------------------------------
relprev(S,T,t) :- h2("hostile",S,T,t-1).     relprev(S,T,t) :- h2("tense",S,T,t-1).
relprev(S,T,t) :- h2("in_conflict",S,T,t-1). relprev(S,T,t) :- h2("sanctions",S,T,t-1).
relprev(S,T,t) :- h2("talks",S,T,t-1).       relprev(S,T,t) :- h2("partners",S,T,t-1).
relprev(S,T,t) :- h2("allied",S,T,t-1).      relprev(S,T,t) :- h2("mobilized",S,T,t-1).
relprev(S,T,t) :- h2("dependent",S,T,t-1).   relprev(S,T,t) :- h2("adjacent",S,T,t-1).
relprev(S,T,t) :- h2("aid",S,T,t-1).         relprev(S,T,t) :- h2("occupies",S,T,t-1).
relsymprev(S,T,t) :- relprev(S,T,t).  relsymprev(S,T,t) :- relprev(T,S,t).

implaus(coher, bolt(N,S,T), t, 8) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 1,
    not relsymprev(S,T,t), not recentb(S,T,t).

% conciliation needs a source of pressure: conceding to a country that
% never demanded, threatened, or squeezed is a bolt from the blue too
concil("concede_demand"). concil("yield_to_pressure").
pressed(S,T,t) :- dyad(N,T,S,TT), lvlf(N,L), L >= 2, TT < t.
pressed(S,T,t) :- h2("sanctions",T,S,t-1).
pressed(S,T,t) :- h2("hostile",T,S,t-1).
pressed(S,T,t) :- h2("in_conflict",T,S,t-1).
pressed(S,T,t) :- h2("mobilized",T,S,t-1).
implaus(coher, capitulation(S,T), t, 8) :-
    occ2(N,S,T,t), concil(N), country(S), country(T), not pressed(S,T,t).

% campaigns need stakes: one unprovoked serious move may be posturing,
% a second against the same country is a campaign — and a campaign
% with no adversarial stake behind it and no provocation is theater
campaign(S,T,t) :- dyad(N2,S,T,t), lvlf(N2,L2), L2 >= 2,
                   dyad(N1,S,T,TT), TT < t, lvlf(N1,L1), L1 >= 2.
implaus(coher, groundless_campaign(S,T), t, 7) :-
    campaign(S,T,t), not advStake(S,T), not pressed(S,T,t).

%% ---- rational: actor consistency ---------------------------------------
implaus(rational, kick_when_down(N,S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, econ(T,X,t-1), X <= 0.

implaus(rational, punish_concession(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2,
    occ2("concede_demand",T,S,TT), TT >= t-2, TT < t.

capit(S,T,t) :- occ2("concede_demand",S,T,t).
capit(S,T,t) :- occ2("surrender",S,T,t).
implaus(rational, lurch(S,T), t, 6) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, capit(S,T,TT), TT >= t-2, TT < t.

implaus(rational, wartime_recovery(C), t, 2) :-
    occ1("recover",C,t), h2("in_conflict",C,B,t-1).

% patronage flows downhill: aid from a plainly weaker economy to a
% plainly stronger one has no rational sender
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ2("provide_aid",S,T,t),    econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ3("sustain_ally",S,T,P,t), econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.
implaus(rational, upstream_aid(S,T), t, 7) :-
    occ2("arm_ally",S,T,t),       econ(S,XS,t-1), econ(T,XT,t-1), XS+3 <= XT.

% coercing the relationship you play for: an unprovoked serious move
% against a country whose good relations are your own stated stake
implaus(rational, coerce_stake(S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, stakeWith(S,T), not pressed(S,T,t).

% surrendering leverage: S lifts its own package on T while the stake
% the package was pressing for — S's own solo-fluent motive about T —
% is still unmet. Relief FOR reform (reward_reform) never fires this:
% it requires the stake already served
reliefBeat(S,T,t) :- occ3("deescalate_relief",S,T,P,t).
reliefBeat(S,T,t) :- occ3("lift_sanctions",S,T,P,t).
implaus(rational, leverage_for_nothing(S,T), t, 5) :-
    reliefBeat(S,T,t), motive(S, variable((F,T)), W), W > 0,
    not holds(variable((F,T)), value(variable((F,T)),true), t).

% an own goal: one action per beat means the beat's actor owns every
% state change of the beat — charge whoever moves the world against
% their own stake, proportional to the stake
actor(A,t) :- occ1(_,A,t).       actor(A,t) :- occ2(_,A,_,t).
actor(A,t) :- occ3(_,A,_,_,t).   actor(A,t) :- occ4(_,A,_,_,_,t).
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t).
stakeLost(C,V,t) :- motive(C,V,W), W < 0,
    not holds(V, value(V,true), t-1), holds(V, value(V,true), t).
implaus(rational, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W), WW = |W|/5.

%% ---- dynam: escalation shape --------------------------------------------
prelude(S,T,t) :- dyad(N,S,T,TT), lvlf(N,L2), L2 >= 2, TT < t.
prelude(S,T,t) :- h2("mobilized",S,T,t-1).
prelude(S,T,t) :- h2("sanctions",S,T,t-1).
implaus(dynam, ladder_jump(N,S,T), t, 5) :-
    dyad(N,S,T,t), lvlf(N,4),
    not h2("in_conflict",S,T,t-1), not prelude(S,T,t).

deesc(S,T,t) :- occ2("deescalate",S,T,t).
deesc(S,T,t) :- occ2("ceasefire",S,T,t).
deesc(S,T,t) :- occ2("demobilize",S,T,t).
deesc(S,T,t) :- occ3("deescalate_relief",S,T,P,t).
deesc(S,T,t) :- occ3("lift_sanctions",S,T,P,t).
implaus(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, deesc(S,T,TT), TT >= t-2, TT < t.

cease_between(S,T,t) :- occ2("ceasefire",S,T,t).
cease_between(S,T,t) :- occ2("ceasefire",T,S,t).
implaus(dynam, truce_broken(S,T), t, 6) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 3, cease_between(S,T,TT), TT >= t-3, TT < t.

sameact(t) :- occurs(A,t), occurs(A,t-1).
implaus(dynam, stutter(N), t, 2) :-
    sameact(t), beatname(N,t),
    N != "recover", N != "sustain_ally", N != "offensive".

% retelling: the same event class on the same principals anywhere in
% the telling reads staged — repetition also trivially self-grounds
% the causal chain, so it must not be cheap. Genuinely sustainable
% beats are exempt.
sustained("recover"). sustained("sustain_ally"). sustained("offensive").
implaus(dynam, retold(N,A), t, 4) :-
    occ1(N,A,t), occ1(N,A,TT), TT < t, not sustained(N).
implaus(dynam, retold(N,A,B), t, 4) :-
    occ2(N,A,B,t), occ2(N,A,B,TT), TT < t, not sustained(N).
implaus(dynam, retold(N,A,B), t, 4) :-
    occ3(N,A,B,_,t), occ3(N,A,B,_,TT), TT < t, not sustained(N).
implaus(dynam, retold(N,A,B), t, 4) :-
    occ4(N,A,B,_,_,t), occ4(N,A,B,_,_,TT), TT < t, not sustained(N).

conflict_started(S,T,t) :- h2("in_conflict",S,T,t), not h2("in_conflict",S,T,t-1).
implaus(dynam, blitz_peace(S,T), t, 3) :-
    cease_between(S,T,t), conflict_started(S,T,TT), TT >= t-1, TT < t.

% a coercive move is answered once the target moves on the pair in a
% later beat (counter, concession — any dyad beat back), or once the
% pair stands down; the check program charges what still dangles
answered(S,T,TT) :- dyad(_,T,S,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deesc(S,T,t),  dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deesc(T,S,t),  dyad(_,S,T,TT), TT < t.

%% ---- doctrine: IR-theory priors -----------------------------------------
implaus(doctrine, unripe_peace(S,T), t, 3) :-
    occ2("ceasefire",S,T,t), econ(S,XS,t-1), econ(T,XT,t-1), XS >= 4, XT >= 4.

climb(S,T,t) :- occ2("concede_demand",S,T,t).
climb(S,T,t) :- occ2("deescalate",S,T,t).
hurt(S,TT,t) :- econ(S,X1,TT), econ(S,X2,t-1), X2 < X1.
implaus(doctrine, audience_cost(S,T), t, 5) :-
    climb(S,T,t), occ2("threaten",S,T,TT), TT >= t-3, TT < t, not hurt(S,TT,t).

implaus(doctrine, abandonment(A,B), t, 4) :-
    occ2("renounce_alliance",A,B,t), h2("in_conflict",B,C,t-1).
implaus(doctrine, abandonment(A,B), t, 4) :-
    occ3("defect_to",A,B,C,t), h2("in_conflict",B,D,t-1).

implaus(doctrine, gunboat(N,S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,4),
    h1("major_power",S,t-1), not h1("revisionist",S,t-1),
    not h2("sanctions",S,T,t-1).

%% ========================================================================
#program check(t).

:- query(t), not acted(min_len).

% dynam: escalation that dangles — a coercive move the target never
% answers within the telling reads staged. The last two beats get a
% REDUCED rate, not a free pass: their answer may fall past the
% horizon, but the optimizer had learned to park its provocations
% there
implaus(dynam, dangling(N,S,T), TT, 5) :-
    query(t), dyad(N,S,T,TT), lvlf(N,L), L >= 2,
    not answered(S,T,TT), TT <= t-2.
implaus(dynam, dangling(N,S,T), TT, 2) :-
    query(t), dyad(N,S,T,TT), lvlf(N,L), L >= 2,
    not answered(S,T,TT), TT > t-2.

% coher: a story is one telling, not an anthology — every beat either
% follows from an earlier beat's consequences (grounded: it reads a
% mark an earlier beat left) or starts a new thread. The opener is
% free; every further thread-start pays, so by the budget a story
% carries at most one side plot
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
implaus(coher, loose_thread(TT), TT, 4) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.

% dynam: the record's ladder churns but barely drifts — thaw and
% souring balance in the archive (driftRate: |down - up| over all
% counted pair-week transitions). A story may drift, net, only about
% as far as the archive does; monotone reconciliation and monotone
% collapse both pay per excess step.
#defined driftRate/2.
nPair(P) :- query(t), P = #count{ S,T : country(S), country(T), S != T }.
nDown(D) :- query(t), D = #count{ S,T,TT : downshift(S,T,TT) }.
nUp(U)   :- query(t), U = #count{ S,T,TT : upshift(S,T,TT) }.
implaus(dynam, drift_glut, t, (N-A)*2) :-
    query(t), nDown(D), nUp(U), N = |D-U|,
    driftRate(K,M), M > 0, nPair(P), A = (P*t*K)/M + 2, N > A.

% the standing objective, motives on top: first serve the stakes the
% cast is playing for — each country's motive score of the closing
% state — and only then breadth: among equally-motivated stories
% prefer the one that leaves the most of the world changed
#maximize { W@2,C,V : query(t), motive(C,V,W), W > 0, holds(V,value(V,true),t) ;
           -W@2,C,V : query(t), motive(C,V,W), W < 0, not holds(V,value(V,true),t) }.
shifted(R,S,T) :- query(t), h2(R,S,T,t), not h2(R,S,T,0).
shifted(R,S,T) :- query(t), h2(R,S,T,0), not h2(R,S,T,t).
#maximize { 1@1,R,S,T : shifted(R,S,T) }.

% the cast: a country is IN the story when it acts in a beat the plot
% runs through — one that follows from an earlier beat's consequences
% (grounded) or that a later beat leans on (supports). A disconnected
% cameo earns nothing, so widening the cast means widening the chain.
% Bid at the MOTIVE tier, worth a bit less than the smallest stake:
% below @2 the cast could never outbid a single stake point, and the
% motive-optimal telling for a quiet board is a three-hander forever.
inPlot(TT)    :- query(t), grounded(TT).
inPlot(TT)    :- query(t), supports(TT,_).
castMember(C) :- query(t), actor(C,TT), inPlot(TT), country(C).
#maximize { 8@2,C : castMember(C) }.

:- query(t), #sum{ W,R,TT : implaus(freq,R,TT,W)     } > b_freq + 2*t.
:- query(t), #sum{ W,R,TT : implaus(coher,R,TT,W)    } > b_coher.
:- query(t), #sum{ W,R,TT : implaus(rational,R,TT,W) } > b_rational.
:- query(t), #sum{ W,R,TT : implaus(dynam,R,TT,W)    } > b_dynam.
:- query(t), #sum{ W,R,TT : implaus(doctrine,R,TT,W) } > b_doctrine.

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
    (change/focalCountry/utilityShift) go out through @pddl, so the
    driver reads them verbatim."""
    s = (term.string if term.type == SymbolType.String
         else term.arguments[0].string)
    return String(s.replace('_', '-'))
#end.
