%% interface.lp -- the seam between the scenario engine and a domain.
%%
%% The engine (scenario-core.lp and its sibling modules in this
%% directory) never names a fluent or an action class. Everything it
%% knows about the world it reads through the predicates declared here;
%% a topic file (the cameo topic's geopolitics.lp, or any other)
%% supplies them. Swapping the topic file retargets the whole engine
%% with zero edits to it or to this file.
%%
%% Time convention: state-indexed predicates (tie, stanceAt, capacity,
%% pressureStanding) describe the WORLD STATE at time t (t=0 is the
%% initial state). Act-indexed predicates (directed) describe the BEAT
%% at step t (t >= 1). Engine templates judging beat t read the state
%% the beat found, i.e. index t-1.
%%
%% ========================================================================
%% Core world interface -- what any domain must supply for the engine
%% to have a world to judge. Each one is coupling, so each one earns
%% its place. NOTE the "must" is not enforced: these too are #defined,
%% so a topic that omits one silences every template reading it rather
%% than failing to ground -- the price of running against a subset of
%% the engine. The toy topic (examples/toy/toy-launch.lp) is the
%% minimal checklist of what a full fill looks like:
%%
%%   agent(A)
%%     The principals: the entities whose pairwise dealings make the
%%     story (countries; firms). Needed because the compiled task
%%     also contains non-principal objects (population groups,
%%     products) and every pair template must not range over them.
%%
%%   actionIntensity(Class, L) / actionSign(Class, pos|neutral|neg)
%%     The signed intensity ladder over action classes. pos = coercive
%%     (L >= 1 orders the ladder; the ladder's top rung, computed by
%%     the engine as the maximum L, is "war level"). neg = conciliatory
%%     (settling and tie-building moves). Unlisted classes are neutral
%%     background. This single ladder powers bolt, ladder_jump, the
%%     campaign shape, the role clash, and the conciliation gate.
%%
%%   tie(A, B, t)
%%     Some standing relation holds between A and B in state t, either
%%     direction (fill it symmetrically). The engine only ever asks
%%     "are these two strangers?" (bolt); WHICH relations count is the
%%     domain's list.
%%
%%   directed(Class, Source, Target, t)
%%     The beat at t is an actor-on-actor act of Class by Source on
%%     Target. The domain supplies it because only the domain knows
%%     which argument positions of which schemas are (actor, target)
%%     and which classes are exempt (mediation, diversion).
%%
%%   motive(Actor, Var, W)
%%     What an actor plays for (W > 0) or against (W < 0), on compiled
%%     world variables. Already domain-neutral in form; usually driver
%%     data. Powers the stakes objective and the own_goal charge.
%%
%%   capacity(Actor, X, t)
%%     A scalar health/resource level in state t (economy; market
%%     share). Powers the kick_when_down charge; domains also read it
%%     for their own families.
%%
#defined agent/1.
#defined actionIntensity/2.
#defined actionSign/2.
#defined tie/3.
#defined directed/4.
#defined motive/3.
#defined capacity/3.

%% ========================================================================
%% Optional structure -- engine templates that read these go quiet if
%% the domain does not supply them:
%%
%%   stanceAt(A, B, R, t)
%%     The pair's position on the domain's RANKED relation ladder in
%%     state t, as a number (higher = more conflictual). Powers the
%%     shape-of-change family: bad_faith, see_saw, drift_glut.
%%
%%   pressureStanding(A, B, t)
%%     A's standing coercive posture on B in state t (massed forces,
%%     sanctions in force, open hostilities). The ladder_jump template
%%     accepts it as prelude: a top-rung move is no jump when the
%%     pressure was already standing.
%%
%%   driftRate(K, M)
%%     The record's own churn: K net ladder shifts per M counted
%%     pair-periods (driver data). Bounds a story's net drift.
%%
%%   resourceOf(V, A)
%%     Numeric variable V is agent A's OWN resource (its economy, its
%%     market share). The causal chain uses it to reject SELF-INFLICTED
%%     numeric grounding: a beat does not follow from an earlier beat
%%     merely because the same actor spent, then read, its own resource
%%     across the two. Absent it, no numeric edge is excluded.
%%
%%   numBound(V, LB, UB)
%%     The compiled numeric variable V's declared scale: constant-delta
%%     effects on V SATURATE at LB and UB (scale.lp) instead of running
%%     off the scale. Declaring it is a SEMANTIC claim about the world
%%     -- an economy measured 0..9 stays 0..9, a further blow at the
%%     floor is absorbed -- and it is also what caps the value range
%%     the grounder must enumerate, which otherwise widens with every
%%     step of horizon. Declare it only where saturation is the world's
%%     truth: any rule comparing V against another fluent (not a mere
%%     threshold) will SEE the clamp. Absent it, numeric effects ground
%%     exactly as the planner wrote them.
%%
#defined stanceAt/4.
#defined pressureStanding/3.
#defined driftRate/2.
#defined resourceOf/2.
#defined numBound/3.

%% ========================================================================
%% Template fills -- content menus for engine templates. Same
%% engine-quiet-if-absent contract:
%%
%%   gateWeight(Class, W)   which sign-neg classes the conciliation
%%                          gate prices, and at what weight (full
%%                          freight vs mere talk). A neg class with no
%%                          gateWeight is never gated.
%%   driven(S, T, t)        the domain found a reason for the
%%                          conciliatory beat at t on (S,T): its
%%                          driver menu fired, or a posited premise
%%                          licenses it. Silences the gate.
%%   chainEdge(TT, t)       the domain's narrative ledger: the beat at
%%                          t answers/cites the told beat at TT, with
%%                          TT < t -- edges point strictly backward in
%%                          time, and the depth recursion (chain.lp)
%%                          ignores any edge that does not. The engine
%%                          adds its own mechanical edges (supports)
%%                          and climbs the union for depth.
%%   sustainedClass(C)      genuinely repeatable classes: exempt from
%%                          stutter and retold.
%%   symmetricClass(C)      classes whose telling is direction-blind
%%                          ("A and B talk"): retold catches the
%%                          argument-swapped rerun.
%%   brokerSymClass(C)      3-actor broker classes whose mediated pair
%%                          swaps the same way under the same broker.
%%   rarity(Class, W)       base-rate rarity of a class, from the
%%                          domain's own record. Unlisted classes pay
%%                          the engine's default: "forgot", never
%%                          "free".
%%   rarityOn(Class,A,B,W)  the same base rate priced ON THE PAIR, for
%%                          domains whose record is per-dyad. Where it
%%                          is defined it OVERRIDES rarity/2 for any
%%                          beat whose LEADING arguments are (A,B) --
%%                          2-, 3- and 4-arg alike -- so a class that
%%                          is routine between these two is not charged
%%                          as though it were routine everywhere. Omit
%%                          it for a class whose first two arguments
%%                          are not its acting pair. Optional: leave it
%%                          undefined and rarity/2 alone prices every
%%                          beat, as it always did.
%%
#defined gateWeight/2.
#defined driven/3.
#defined chainEdge/2.
#defined sustainedClass/1.
#defined symmetricClass/1.
#defined brokerSymClass/1.
#defined rarity/2.
#defined rarityOn/4.

%% ========================================================================
%% The abduction license -- the engine owns the mechanism (at most one
%% posit, necessity via the @0 minimize, the coverage floor); the
%% domain owns the menu and its teeth:
%%
%%   candidatePremise(A)      the menu of unobservable premises the
%%                            analyst may posit (at most one is).
%%   premiseDriver(S,T,A,t)   the posited premise A licenses the beat
%%                            at t on (S,T). Feeds the engine's
%%                            coverage count; the domain also routes
%%                            it into driven/3 and its own ledger.
%%
%% Rebuttal (the story must not contradict its premise) stays in the
%% domain as integrity constraints over its own projections.
%%
#defined candidatePremise/1.
#defined premiseDriver/4.

%% ========================================================================
%% Roles -- the domain elects or is told them; the engine runs the
%% role-shaped objectives (depth @4, exchange @3) and the opposition
%% ticket:
%%
%%   protagonist(A)        whose story this is (at most one in
%%                         practice; the engine does not enforce it).
%%   antagonist(A)         the opposing force (several allowed).
%%   dismissedClash(A,TT)  the domain disqualifies the clash at TT
%%                         from punching A's opposition ticket
%%                         (e.g. a demand bought off within two
%%                         beats is scripted opposition).
%%
#defined protagonist/1.
#defined antagonist/1.
#defined dismissedClash/2.

%% ========================================================================
%% Realism budgets -- the engine owns the one budget constraint
%% (reified implausibility/4 summed per pool, query-gated); the domain
%% declares the pools and their caps:
%%
%%   inPool(Family, Pool)   family -> budget pool. Engine families to
%%                          place: contact (bolt), continuity
%%                          (episodic), pacing (ladder_jump,
%%                          bad_faith, see_saw, drift_glut),
%%                          repetition (stutter, retold), motivation
%%                          (thaw_from_nowhere), selfinterest
%%                          (kick_when_down, own_goal), novelty
%%                          (base_rate, unlisted) -- plus any family
%%                          the domain derives itself.
%%   poolCap(Pool, B, t)    the pool's cap when the story is judged at
%%                          horizon t (declare inside #program
%%                          check(t); caps may scale with t).
%%
#defined inPool/2.
#defined poolCap/3.
%% implausibility/4 -- the charge bus -- is declared in the engine -> topic
%% section below: it is written by the engine (chain.lp, realism.lp) AND by
%% the topic, and read only by budget.lp, so it belongs with the read-backs
%% rather than in any single writer.

%% ########################################################################
%% ENGINE -> TOPIC (read-backs) -- the OTHER direction of the contract.
%%
%% Everything ABOVE this line is domain -> engine: predicates the topic
%% SUPPLIES and the engine reads. Everything below is the reverse: engine-
%% derived predicates a topic reads BACK. Declaring them #defined is what
%% lets a topic be combined with any SUBSET of the engine layers -- omit a
%% layer and the topic's rules that cite its predicates go quiet instead of
%% failing to ground (an undefined body atom).
%%
%% Each read-back below names the module that SUPPLIES it: citing the
%% predicate in a topic creates a load-time dependency on that module.
%% (Cite-counts from the cameo topic's geopolitics.lp are shown for
%% reference.)
%%
%%   reification.lp -- the occurs/2 and holds/3 vocabulary:
%%     holds1(N,A,t)        a unary boolean fluent, by name         (4)
%%     holds2(N,A,B,t)      a dyadic boolean fluent, by name       (65)
%%     event1(N,A,t)        a 1-arg beat, name + actor              (1)
%%     event2(N,A,B,t)      a 2-arg beat                           (31)
%%     event3(N,A,B,C,t)    a 3-arg beat                           (22)
%%     event4(N,A,B,C,D,t)  a 4-arg beat                            (7)
%%
%%   shapes.lp -- shared derived shapes:
%%     interacted(S,T,t)    S and T both stood in the beat at t     (4)
%%     campaign(S,T,t)      a second serious move on the (S,T) pair (1)
%%
%%   realism.lp -- one family predicate a topic drives on:
%%     motiveDriven(t)      the beat at t was not priced by the
%%                          motivation family (a driver candidate)  (10)
%%
%%   abduction.lp -- the premise mechanism:
%%     posit(A)             premise A was posited (at most one)     (12)
%%
%%   roles.lp -- the opposition machinery:
%%     roleClash(A,t)       antagonist A moved seriously on the
%%                          protagonist at t (feeds dismissedClash)  (1)
%%
#defined holds1/3.        % reification.lp
#defined holds2/4.        % reification.lp
#defined event1/3.        % reification.lp
#defined event2/4.        % reification.lp
#defined event3/5.        % reification.lp
#defined event4/6.        % reification.lp
#defined interacted/3.    % shapes.lp
#defined campaign/3.      % shapes.lp
#defined motiveDriven/1.  % realism.lp
#defined posit/1.         % abduction.lp
#defined roleClash/2.     % roles.lp

%% ========================================================================
%% The forking seam -- supplied by the DRIVER, not by an encoding.
%%
%% `ScenarioEngine.forks(seed, ...)` hands a told story back to the
%% solver so it can pick where to fork it, and the story travels as
%% externals:
%%
%%   seedBeat(A, t)
%%     beat A was told at t in the story being forked. Raised for one
%%     enumeration and lowered after; FALSE IS INERT, so a solve with
%%     no seed raised is exactly the solve it always was.
%%
%% Reading them is a topic's choice, and it is what buys a deep cut. A
%% topic that wants solver-chosen cuts derives agreement prefix-shaped
%% (agree(t) :- agree(t-1), seedBeat(A,t), occurs(A,t)) and bids its
%% depth ABOVE the engine's own stack -- the engine tops out at @4, so
%% @5 says "retell as much of the seed as a genuinely different story
%% allows" without ever outranking a story judgement. WHAT COUNTS as
%% different is not decided here either: it is the run's own diversity
%% contract, the spread fingerprint the driver bans on entry. See
%% topics/winedark/winedark.lp for a worked retell block.
%%
%% Declared here rather than raised here: an `#external` in this file
%% would ground one atom per ground action per step for EVERY topic,
%% including the ones that never fork. A topic that wants the seam
%% declares the external itself; this declaration only keeps a rule
%% that cites it grounding quietly where it does not -- the same
%% contract every read-back above runs on. forks() warns rather than
%% degrading in silence when the program it is driving declares none.
%%
#defined seedBeat/2.      % ScenarioEngine.forks()

%% The charge bus: many writers, one reader. WRITTEN by chain.lp
%% (episodic), realism.lp (every family) and the topic itself; READ
%% only by budget.lp (summed per pool, and the @-1 ordinariness tiebreak).
%% Its single declaration lives here, on the seam, not in any writer.
#defined implausibility/4.
