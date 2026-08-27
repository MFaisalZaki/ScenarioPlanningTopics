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
