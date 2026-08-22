%% interface.lp -- the seam between the scenario engine and a domain (v3):
%% the v2 contract, plus the foresight instruments.
%%
%% The engine (scenario-core.lp and its sibling modules in this
%% directory) never names a fluent or an action class. Everything it
%% knows about the world it reads through the predicates declared here;
%% a topic file supplies them. Swapping the topic file retargets the
%% whole engine with zero edits to it or to this file.
%%
%% WHAT CHANGED IN V2. The v1 contract asked the topic for *derived*
%% world predicates (tie/3, stanceAt/4, pressureStanding/3, capacity/3,
%% directed/4) and left the deriving rules to the topic. V2 keeps every
%% one of those predicates -- a topic may still supply them directly --
%% but adds DATA TABLES from which the engine's world.lp derives them
%% itself: name the fluents that count as ties (tieRel), rank the
%% stance ladder (ladderRank), name the pressure marks (pressureMark)
%% and the settling classes (settlingClass), point at the capacity
%% function (capacityFluent), and the projection rules come with the
%% engine. A topic then consists of a PDDL domain, fact tables, and
%% only the rules that are irreducibly its own.
%%
%% Time convention: state-indexed predicates (tie, stanceAt, capacity,
%% pressureStanding) describe the WORLD STATE at time t (t=0 is the
%% initial state). Act-indexed predicates (directed) describe the BEAT
%% at step t (t >= 1). Engine templates judging beat t read the state
%% the beat found, i.e. index t-1.
%%
%% ========================================================================
%% Core world interface -- what any domain must supply for the engine
%% to have a world to judge. The "must" is not enforced: these are
%% #defined, so a topic that omits one silences every template reading
%% it rather than failing to ground -- the price of running against a
%% subset of the engine.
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
%%   motive(Actor, Var, W)
%%     What an actor plays for (W > 0) or against (W < 0), on compiled
%%     world variables. Already domain-neutral in form; usually driver
%%     data. Powers the stakes objective, the own_goal charge, and (with
%%     tieFluent below) the engine's derived stakes.
%%
#defined agent/1.
#defined actionIntensity/2.
#defined actionSign/2.
#defined motive/3.

%% ========================================================================
%% The world tables (NEW in v2) -- data from which world.lp derives the
%% projection predicates below. Every table is optional; an omitted
%% table leaves its projection to the topic (or silent).
%%
%%   tieRel(F)          dyadic fluents that count as a standing relation
%%                      -- world.lp derives tie/3 from them, both
%%                      directions.
%%   ladderRank(F, R)   the RANKED relation ladder: dyadic fluent F sits
%%                      at rung R (higher = more conflictual). world.lp
%%                      derives stanceAt/4; the top rung also reads as
%%                      standing pressure.
%%   pressureMark(F)    dyadic fluents that are a standing coercive
%%                      posture (massed forces, sanctions in force).
%%                      world.lp runs the liveMark/steppedOver ledger
%%                      over them: a mark the pair's own settlement
%%                      stepped over stops counting as pressure.
%%   settlingClass(C)   classes whose telling CLOSES a quarrel on the
%%                      pair (ceasefire, the thaw classes). Powers
%%                      pairCalm, quarrelClosed, settledSince and the
%%                      liveMark ledger.
%%   yieldClass(C)      classes that read as giving in (concessions,
%%                      surrender). Powers the coherence pack's
%%                      unprovoked_yield charge.
%%   capacityFluent(F)  the numeric function measuring each agent's
%%                      health (economy; market share). world.lp derives
%%                      capacity/3 and the resourceOf/2 default from it.
%%   tieFluent(F)       the affiliative subset of tieRel: a positive
%%                      motive on such a fluent reads "S wants good
%%                      relations with T". Powers the engine's derived
%%                      affiliativeStake/adversarialStake.
%%   dyadExempt(C)      classes whose first two arguments are NOT an
%%                      (actor, target) principal pair -- exempt from
%%                      world.lp's directed/4 default. A topic whose
%%                      class maps its pair elsewhere (a 4-arg schema,
%%                      an actor->beneficiary reading) exempts the class
%%                      and supplies its own directed/4 rows.
%%
#defined tieRel/1.
#defined ladderRank/2.
#defined pressureMark/1.
#defined settlingClass/1.
#defined yieldClass/1.
#defined capacityFluent/1.
#defined tieFluent/1.
#defined dyadExempt/1.

%% ========================================================================
%% The world projection -- the predicates the engine's judgment layers
%% actually read. With the tables above filled, world.lp derives every
%% one of them; a topic may also (or instead) supply them directly,
%% exactly as in v1. Duplicated derivation is harmless: same atoms.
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

%% ========================================================================
%% Optional structure (unchanged from v1):
%%
%%   driftRate(K, M)    the record's own churn: K net ladder shifts per
%%                      M counted pair-periods. Bounds a story's net
%%                      drift (drift_glut). Declare at most ONE row --
%%                      each row grounds its own drift_glut charge.
%%   numBound(V,LB,UB)  the compiled numeric variable V's declared
%%                      scale: constant-delta effects on V SATURATE at
%%                      LB and UB (scenario-core.lp) instead of running
%%                      off the scale. A SEMANTIC claim about the world;
%%                      also what caps the grounder's value range.
%%
#defined driftRate/2.
#defined numBound/3.

%% ========================================================================
%% Template fills -- content menus for engine templates (v1 set):
%%
%%   gateWeight(Class, W)   which sign-neg classes the conciliation
%%                          gate prices, and at what weight. A neg
%%                          class with no gateWeight is never gated.
%%   driven(S, T, t)        the domain found a reason for the
%%                          conciliatory beat at t on (S,T). Silences
%%                          the gate. In v2 the driver/5 bus (below)
%%                          derives it too.
%%   chainEdge(TT, t)       the narrative ledger: the beat at t answers
%%                          the told beat at TT < t. Open bus: the
%%                          engine adds mechanical edges (supports) and
%%                          driver citations; depth climbs the union.
%%   sustainedClass(C)      genuinely repeatable classes: exempt from
%%                          stutter and retold.
%%   symmetricClass(C)      classes whose telling is direction-blind:
%%                          retold catches the argument-swapped rerun.
%%   brokerSymClass(C)      3-actor broker classes (arguments broker,
%%                          side, side): the mediated pair swaps the
%%                          same way under the same broker. In v2 also
%%                          the engine's notion of a mediation beat
%%                          (brokered/4, the brokered_channel driver).
%%   rarity(Class, W)       base-rate rarity of a class. Unlisted
%%                          classes pay the engine's default.
%%   rarityOn(Class,A,B,W)  the same base rate priced ON THE PAIR, for
%%                          domains whose record is per-dyad. Where it
%%                          is defined it OVERRIDES rarity/2 for any
%%                          beat whose LEADING arguments are (A,B) --
%%                          2-, 3- and 4-arg alike (told/4). Omit it
%%                          for a class whose first two arguments are
%%                          not its acting pair.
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
%% The packs (NEW in v2) -- optional engine layers a domain switches on
%% by declaring the fact. Off, each pack grounds to nothing, so a v1
%% topic runs unchanged:
%%
%%   enable(drivers)     the generic conciliation-driver menu
%%                       (drivers.lp): told_pressure, own_campaign,
%%                       under_pressure, bond, reciprocity, mutual_hurt,
%%                       told_losses, strain, common_foe, encircled,
%%                       second_front, thread, brokered_channel -- every
%%                       driver expressible in interface vocabulary,
%%                       each feeding driven/3, the drivenBy ledger and
%%                       the causal chain at once.
%%   enable(coherence)   the generic coherence family (patterns.lp):
%%                       unprovoked_yield, groundless_campaign,
%%                       moot_demand.
%%   enable(dynamics)    the generic dynamics family (patterns.lp):
%%                       dangling (a serious move the target never
%%                       answers), loaded_gun (a pressure mark a
%%                       settlement stepped over, still standing at the
%%                       close).
%%
%% A pack's charges land in engine family names (coherence, dynamics)
%% -- a domain that enables one must map the family into a pool
%% (inPool) like any other.
%%
#defined enable/1.

%% ========================================================================
%% The driver bus (NEW in v2) -- motivation with provenance, one write:
%%
%%   driver(S, T, Reason, Cites, t)
%%     The beat at t on (S,T) has a reason. Cites is the told beat the
%%     reason leans on (an earlier timestep), or `none` for a reason
%%     read off standing state. From one driver/5 atom the engine
%%     derives all three of what v1 topics wrote separately: driven/3
%%     (silencing the conciliation gate), drivenBy/2 (the shown
%%     ledger), and -- when Cites is a timestep -- chainEdge/2 (the
%%     narrative edge into the causal chain). v1's separate predicates
%%     remain open for direct writes.
%%
%%   drivenBy(t, Reason)
%%     The shown ledger: why the beat at t happened. Engine-derived
%%     from the bus; topics may also write it directly.
%%
#defined driver/5.
#defined drivenBy/2.

%% ========================================================================
%% Sequence templates (NEW in v2, patterns.lp) -- windowed follow-up
%% charges as DATA. The domain names class sets and instantiates the
%% template; the engine grounds the charge:
%%
%%   classIn(Set, Class)     Class belongs to the named set. A set is
%%                           filled by facts or by the domain's own
%%                           rules (e.g. every class above intensity 2).
%%   afterCharge(Family, Reason, SetA, SetB, Dir, K, W)
%%     A beat of a SetA class by (S,T) within K beats after a SetB
%%     class beat on the pair pays W in Family, reason seq(Reason,S,T).
%%     Dir orients the earlier beat: same = by (S,T) too, rev = by
%%     (T,S), any = either. Covers the flip-flop / broken-truce /
%%     punished-concession / lurch shapes of v1 topics as single rows.
%%     Reason keys the charge atom: keep it UNIQUE per family, or two
%%     rows' charges on the same beat merge into one.
%%
#defined classIn/2.
#defined afterCharge/7.

%% ========================================================================
%% The foresight instruments (NEW in v3, foresight.lp) -- the analyst's
%% standing questions, as data. Borrowed from the Centre for Strategic
%% Futures' handbook "Thinking About Tomorrow" (see foresight.lp's
%% header): backcasting anchors and wind-tunnel pins, plus the signpost
%% read-out they feed (declared with the read-backs below). These are
%% PER-RUN facts -- their natural channel is the driver-facts side of a
%% run (Topic.facts(), task.extra_facts), though a topic may ship
%% standing ones -- and every one is inert when absent. Unlike the
%% read-backs, a mis-spelled instrument fails LOUD (UNSAT), which is
%% what a hard constraint owes its author.
%%
%%   anchor(V, true|false)  BACKCASTING: the telling must CLOSE with
%%                          compiled variable V at this value -- V in
%%                          the motive/3 spelling,
%%                          variable((@q("fluent"), args...)). The
%%                          engine then tells the soundest story that
%%                          REACHES the named future (desired or
%%                          feared); UNSAT is the answer "no sound
%%                          path exists".
%%   anchorAtLeast(V, K)    ...the numeric forms: V closes at/above K,
%%   anchorAtMost(V, K)     respectively at/below K.
%%   enact(A, TT)           WIND-TUNNELLING: the exact compiled action
%%                          A is the beat at TT -- A in occurs/2
%%                          spelling, action((@q("class"), args...)).
%%                          A pin the world cannot execute is UNSAT:
%%                          the strategy does not survive contact.
%%   enactOn(C, S, T, TT)   the class-level pin, on directed/4's
%%                          normal form: some C-class beat by S on T
%%                          at beat TT.
%%   refrain(C)             the forsworn move: no C-class beat is told.
%%   refrainOn(C, S, T)     ...none by S on T.
%%   mute(A)                the benched actor: A initiates no beat
%%                          (the withdrawal probe).
%%
#defined anchor/2.
#defined anchorAtLeast/2.
#defined anchorAtMost/2.
#defined enact/2.
#defined enactOn/4.
#defined refrain/1.
#defined refrainOn/3.
#defined mute/1.

%% ========================================================================
%% The abduction license (unchanged mechanism; premise_max in tuning.lp
%% lifts the at-most-one ceiling where a domain wants several):
%%
%%   candidatePremise(A)      the menu of unobservable premises.
%%   premiseDriver(S,T,A,t)   the posited premise A licenses the beat
%%                            at t on (S,T). Feeds the coverage floor;
%%                            in v2 the engine also routes it into
%%                            driven/3 and the drivenBy ledger itself.
%%   premiseLicensed(S,T,t)   a posited premise waives the coherence
%%                            pack's groundless_campaign on (S,T) at t.
%%
#defined candidatePremise/1.
#defined premiseDriver/4.
#defined premiseLicensed/3.

%% ========================================================================
%% Roles -- the domain elects or is told them; the engine runs the
%% role-shaped objectives and tickets:
%%
%%   protagonist(A)        whose story this is.
%%   antagonist(A)         the opposing force (several allowed); every
%%                         holder must clash (roles.lp).
%%   dismissedClash(A,TT)  the domain disqualifies the clash at TT from
%%                         punching A's opposition ticket.
%%
%%   supporter(C)          NEW: the supporting cast. Every holder must
%%                         help (helpBeat) and never turn on the
%%                         protagonist (disloyal); an engaged supporter
%%                         (spineHelp) bids on the exchange tier. The
%%                         engine owns ticket, exclusion and bids; the
%%                         domain says what helping MEANS:
%%   helpBeat(C, t)        C helped the protagonist's cause at t.
%%   spineHelp(C, t)       ...and did so ON the focal quarrel.
%%   disloyal(C, t)        C moved against the protagonist at t.
%%
#defined protagonist/1.
#defined antagonist/1.
#defined dismissedClash/2.
#defined supporter/1.
#defined helpBeat/2.
#defined spineHelp/2.
#defined disloyal/2.

%% ========================================================================
%% Realism budgets -- the engine owns the one budget constraint; the
%% domain declares the pools and their caps:
%%
%%   inPool(Family, Pool)   family -> budget pool. Engine families to
%%                          place: contact, continuity, pacing,
%%                          repetition, motivation, selfinterest,
%%                          novelty -- plus coherence and dynamics when
%%                          their packs are enabled, plus any family
%%                          the domain derives itself. budget.lp's
%%                          canary (unpooledFamily/1) names any family
%%                          that fired outside every pool.
%%   poolCap(Pool, B, t)    the pool's cap when the story is judged at
%%                          horizon t (declare inside #program
%%                          check(t); caps may scale with t).
%%
#defined inPool/2.
#defined poolCap/3.
%% implausibility/4 -- the charge bus -- is declared in the read-back
%% section below: written by the engine AND the topic, read by budget.lp.

%% ########################################################################
%% ENGINE -> TOPIC (read-backs) -- the OTHER direction of the contract.
%% Declaring them #defined lets a topic combine with any SUBSET of the
%% engine layers. Each names the module that supplies it.
%%
%%   reification.lp -- the occurs/2 and holds/3 vocabulary:
%%     holds1(N,A,t)        a unary boolean fluent, by name
%%     holds2(N,A,B,t)      a dyadic boolean fluent, by name
%%     event1(N,A,t)        a 1-arg beat, name + actor
%%     event2(N,A,B,t)      a 2-arg beat
%%     event3(N,A,B,C,t)    a 3-arg beat
%%     event4(N,A,B,C,D,t)  a 4-arg beat
%%     told(N,A,B,t)        NEW: any beat of 2+ arguments, keyed on its
%%                          first two -- the principals' normal form
%%                          the repetition family and topics key on.
%%
%%   world.lp -- shared shapes and the settlement ledger:
%%     interacted(S,T,t)    S and T both stood in the beat at t
%%     campaign(S,T,t)      a second serious move on the (S,T) pair
%%     coerciveBeat(S,T,t)  a serious coercive move by S on T at t
%%     warmBeat(S,T,t)      NEW: a sign-neg (conciliatory) move
%%     pairCalm(S,T,t)      NEW: the pair made peace on stage at t
%%     quarrelClosed(A,B,TT,t) NEW: the pressure told at TT has since
%%                          settled
%%     settledSince(S,T,t)  NEW: the pair settled and nothing reopened
%%     pressed(S,T,t)       NEW: S is under live pressure from T
%%     liveMark(F,S,T,t)    NEW: pressure mark F stands and is LIVE
%%     steppedOver(F,S,T,t) NEW: ...or was stepped over by a settlement
%%     affiliativeStake(S,T) NEW: S plays for good relations with T
%%     adversarialStake(S,T) NEW: S has a reason to coerce T
%%     brokered(M,S,T,TT)   NEW: M mediated the (S,T) pair at TT
%%
%%   realism.lp -- one family predicate a topic drives on:
%%     motiveDriven(t)      the beat at t was not priced by the
%%                          motivation family (a driver candidate)
%%
%%   foresight.lp -- the monitoring read-out:
%%     signpost(TT)         the story's close depends on the beat at
%%                          TT: the anchored future's standing writes
%%                          (the closing beat, when nothing is
%%                          anchored), closed backwards over the
%%                          causal chain -- the beats an analyst
%%                          would watch for
%%
%%   abduction.lp -- the premise mechanism:
%%     posit(A)             premise A was posited
%%
%%   roles.lp -- the opposition machinery:
%%     roleClash(A,t)       antagonist A moved seriously on the
%%                          protagonist at t (feeds dismissedClash)
%%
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
#defined interacted/3.    % world.lp
#defined campaign/3.      % world.lp
#defined coerciveBeat/3.  % world.lp
#defined warmBeat/3.      % world.lp
#defined pairCalm/3.      % world.lp
#defined quarrelClosed/4. % world.lp
#defined settledSince/3.  % world.lp
#defined pressed/3.       % world.lp
#defined liveMark/4.      % world.lp
#defined steppedOver/4.   % world.lp
#defined affiliativeStake/2. % world.lp
#defined adversarialStake/2. % world.lp
#defined brokered/4.      % world.lp
#defined motiveDriven/1.  % realism.lp
#defined posit/1.         % abduction.lp
#defined roleClash/2.     % roles.lp
#defined signpost/1.      % foresight.lp

%% The charge bus: many writers, one reader. WRITTEN by chain.lp
%% (episodic), realism.lp (every family), patterns.lp (the packs) and
%% the topic itself; READ only by budget.lp. Its single declaration
%% lives here, on the seam, not in any writer.
#defined implausibility/4.
