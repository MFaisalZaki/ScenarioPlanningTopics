%% macrofin.lp -- the macro-financial topic: implements interface.lp for
%% the crisis domain, and carries the irreducibly topical rules the
%% engine cannot own.
%%
%% Everything the engine (the polyscene encodings/) knows about this
%% world it reads through interface.lp; this file supplies those
%% predicates and then keeps:
%%   * the conciliation driver menu -- what counts as a REASON for
%%     confidence to come back, which is the whole substance of this
%%     topic and has no domain-independent form
%%   * the content halves of the shape families: coher's unbacked
%%     guarantee and unforced rescue, dynam's policy whipsaw and the
%%     guarantee-then-freeze sequence, rational's actor-consistency
%%     charges
%%   * the macro-finance doctrine family entire -- Mundell-Fleming's
%%     trilemma, Bagehot's rule, Eichengreen-Hausmann original sin, the
%%     sovereign-bank diabolic loop, Kydland-Prescott time inconsistency:
%%     named theories with no domain-independent analog, so no false
%%     generality is attempted
%%   * the condition-gated role elections and the supporting cast
%%   * the abduction MENU and its rebuttals (the mechanism is engine's)
%%   * the budget POOLS and their caps
%%   * nine diversity AXES of its own (features.lp carries the seven
%%     generic ones and the behaviour contract): five tonal, four
%%     analyst-facing. Pure read-out, like the engine's
%%
%% Swap this file for geopolitics.lp to retarget the engine; the
%% polyscene encodings (interface.lp among them) never change.

%% the domain's budgets (the engine caps each pool at these; families
%% never trade off across pools). Loosen a register with -c b_freq=30.
#const b_coher    = 6.
#const b_dynam    = 8.
#const b_rational = 6.
#const b_freq     = 6.   % scales: the freq pool cap is b_freq + 2 per beat
#const b_motive   = 6.
#const b_doctrine = 8.

% the buffer levels the topical families read. The DOMAIN's thresholds
% are inlined by the grounder (MacrofinTopic.DOCTRINE); these are the
% ENCODING's, and they are separate on purpose -- what an action needs
% on hand and what a story finds implausible are different questions.
#const thin_buffer  = 2.   % at or below this, the defences are gone
#const solid_buffer = 5.   % at or above this, the country is not squeezed

% driver facts (present in a data-grounded task; absent in a bare
% standalone run, where every rule reading them just goes quiet)
#defined instrumentRate/2.    % iMaPP: per-instrument-family action counts
#defined actionRate/2.        % the record's per-class rarity weight
#defined stressWeight/2.      % the panel's stress score per country
#defined claimWeight/3.       % BIS: bilateral claim volumes
#defined driftRate/2.         % the record's net confidence churn
#defined motive/3.            % directed end-state stakes
#defined focalEconomy/1.      % a named protagonist  (task facts; absent,
#defined antagonistParty/1.   % named opposition      the condition-gated
#defined supportParty/1.      % named supporters      elections rule)

%% ========================================================================
#program base.

%% ---- principals & the core interface fills -----------------------------
% BOTH kinds are principals. The market has to be an agent, not a state
% variable: the engine's opposition ticket (roles.lp) requires the
% antagonist to MOVE on the protagonist, and a threshold cannot move.
country(C)     :- has(C, type("country")).
institution(I) :- has(I, type("institution")).
agent(A) :- country(A).
agent(A) :- institution(A).

% the signed intensity ladder. Only moves ON a counterpart get a rung:
% the macroprudential and monetary classes are an authority acting on
% its own system, so they are neutral background here and the topic's
% own families price them instead.
ladderLevel("reprice",1).                 ladderLevel("reprice_calm",1).
ladderLevel("reprice_peer",1).
ladderLevel("sudden_stop",2).             ladderLevel("attack_peg",2).
ladderLevel("impose_controls",2).         ladderLevel("close_swap_line",2).
ladderLevel("run_on_banks",3).            ladderLevel("restructure_debt",3).
ladderLevel("restructure_preemptive",3).
ladderLevel("cut_off",4).                 ladderLevel("default_on_debt",4).

actionIntensity(N,L) :- ladderLevel(N,L).
actionSign(N,pos)    :- ladderLevel(N,L), L >= 1.
actionSign(N,neg)    :- reliefClass(N).
actionSign(N,neg)    :- signalClass(N).

% capacity := the buffer fluent (reserves + bank capital)
buffer(C,X,0)   :- numval(variable(("buffer",C)), X, 0).
capacity(C,X,0) :- buffer(C,X,0).

% a country's buffer is ITS OWN resource -- so the causal chain does not
% let a country self-ground a beat by spending then re-reading its
% reserves (the intervene/recapitalize/honour gates all read it)
resourceOf(variable(("buffer",C)), C) :- country(C).

% tie := any standing relation on the pair, either direction. The engine
% only ever asks "are these two strangers?" (bolt).
%
% funding_open IS a tie: a market that lends to you freely is not a
% stranger to you. That makes the engine's contact family structurally
% quiet in this topic -- the market has SOME relation to every sovereign
% on the board, so `bolt` can never fire on a market move. Stated as a
% fact about the world rather than worked around: there are no strangers
% in a funding market.
tieRel("funding_open"). tieRel("wary").      tieRel("shut_out").
tieRel("in_default").   tieRel("exposed").   tieRel("partners").
tieRel("swap_line").    tieRel("pegged").    tieRel("program").
tie(S,T,0) :- holds2(F,S,T,0), tieRel(F).
tie(S,T,0) :- holds2(F,T,S,0), tieRel(F).

% stanceAt := the pair's rung on the CONFIDENCE ladder, as a number
% (higher = worse access). Powers the shape-of-change family
% (bad_faith, see_saw, drift_glut) in the engine -- which is exactly
% right here: confidence that steps down and back up inside a window is
% the signature of a story that does not hold together.
confidenceRank("funding_open",0). confidenceRank("wary",1).
confidenceRank("shut_out",2).     confidenceRank("in_default",3).
stanceAt(L,C,R,0) :- holds2(F,L,C,0), confidenceRank(F,R).

% pressureStanding := a standing coercive posture. The market's is the
% squeeze already in force; the sovereign's is capital controls, which
% are aimed at exactly one counterparty even though the fluent is unary.
% The ladder_jump template accepts either as prelude.
pressureStanding(L,C,0) :- holds2("wary",L,C,0).
pressureStanding(L,C,0) :- holds2("shut_out",L,C,0).
pressureStanding(L,C,0) :- holds2("in_default",L,C,0).
pressureStanding(C,L,0) :- holds1("controls",C,0), institution(L).

% schemas whose second argument is not the TARGET of the act -- the
% anchor a currency is pegged to is a reference point, not a counterpart
% being acted on. Without the exemption, devaluing reads as an attack on
% the anchor.
dyadExempt("intervene_fx"). dyadExempt("devalue").

%% ---- the registers -----------------------------------------------------
% relief: the classes that put funding, reserves or forbearance back.
% These pay full freight at the conciliation gate.
reliefClass("resume_lending").  reliefClass("restore_access").
reliefClass("open_swap_line").  reliefClass("extend_bilateral").
reliefClass("grant_program").   reliefClass("lift_controls").
% signal: cheaper conciliatory moves -- the sovereign showing good faith
% rather than anyone handing over money.
signalClass("honour_debt").     signalClass("comply_conditionality").

% the macroprudential register, by iMaPP instrument family. Whipsaw is
% judged WITHIN a family: tightening capital and loosening the borrower
% limits in successive months is a policy mix, not a reversal.
mpFamily("tighten_capital",   capital).   mpFamily("release_capital",  capital).
mpFamily("tighten_borrower",  borrower).  mpFamily("loosen_borrower",  borrower).
mpFamily("tighten_liquidity", liquidity).
mpFamily("tighten_fx",        fx).
mpDirection("tighten_capital",   tighten). mpDirection("release_capital", loosen).
mpDirection("tighten_borrower",  tighten). mpDirection("loosen_borrower", loosen).
mpDirection("tighten_liquidity", tighten).
mpDirection("tighten_fx",        tighten).
% the monetary pair rides the same machinery
mpFamily("hike_rate", rate).  mpFamily("cut_rate", rate).
mpDirection("hike_rate", tighten). mpDirection("cut_rate", loosen).

% the [LV] crisis-response classes, by what they are
rescueClass("recapitalize"). rescueClass("recapitalize_tight").
rescueClass("nationalize").
guaranteeClass("guarantee_deposits"). guaranteeClass("guarantee_deposits_tight").
overhangClass("restructure_debt"). overhangClass("restructure_preemptive").
creditEvent("cut_off"). creditEvent("default_on_debt").

%% ---- template fills the engine's generic families read ------------------
% the conciliation gate: which sign-neg classes are priced, and at what
% weight. Handing over money pays full freight; a signal is cheaper.
% Confidence returning for no reason is this topic's central
% implausibility, so the relief weights are deliberately at the top of
% the range.
gateWeight("resume_lending",5).   gateWeight("restore_access",5).
gateWeight("open_swap_line",5).   gateWeight("extend_bilateral",5).
gateWeight("grant_program",5).    gateWeight("lift_controls",4).
gateWeight("honour_debt",3).      gateWeight("comply_conditionality",3).

% dramaturgy exemptions. Intervening in the market and providing
% liquidity are genuinely repeatable -- a defence is a campaign, not an
% announcement -- so they are exempt from stutter and retold.
sustainedClass("intervene_fx"). sustainedClass("provide_liquidity").
sustainedClass("attack_peg").
% the swap line is opened jointly and reads the same either way round
symmetricClass("open_swap_line"). symmetricClass("close_swap_line").

% base-rate rarity (novelty family). In a data-grounded run this comes
% from the record: iMaPP counts per instrument family for the
% macroprudential classes, the crisis-response frequencies from
% Laeven-Valencia for the rest. Unlisted classes pay the engine's
% default -- "forgot", never "free".
rarity(N,W) :- actionRate(N,W).

%% ---- the abduction menu (the mechanism is the engine's) ----------------
% the analyst may posit ONE unobservable premise. These are the things a
% published series structurally cannot show: what a supervisor knows
% about a bank's book, what a facility was privately promised, where the
% losses actually sit.
candidatePremise(hidden_losses(C))      :- country(C).
candidatePremise(private_assurance(A,C)) :- country(A), country(C), A != C.
candidatePremise(supervisory_forbearance(C)) :- country(C).
candidatePremise(deposit_flight(C))     :- country(C).

% the escalation premises' teeth: an assumed hole in the balance sheet
% licenses a run the published numbers do not justify
premiseRun(C) :- posit(hidden_losses(C)).
premiseRun(C) :- posit(deposit_flight(C)).

%% ---- the budget pools ---------------------------------------------------
% each family -> its pool; the engine sums implausibility per pool and
% caps it. The engine's hoisted families join the topical family they
% share a concern with, so no story can buy an implausible rescue out of
% slack left in its repetition budget.
inPool(coher, p_coher).       inPool(contact, p_coher).
inPool(continuity, p_coher).
inPool(dynam, p_dynam).       inPool(pacing, p_dynam).
inPool(repetition, p_dynam).
inPool(rational, p_rational). inPool(selfinterest, p_rational).
inPool(novelty, p_freq).
inPool(motivation, p_motive).
inPool(doctrine, p_doctrine).

%% ---- roles: the protagonist (condition-gated election) -----------------
% whose crisis this is. The record nominates on STRESS, not on volume --
% which is the one place this topic can do better than the cameo
% elections, where the half-max news gate is degenerate on any panel
% containing a hegemon. Stress is a level, and the biggest economy on
% the board is not automatically the most stressed one.
% The gate is 75% of the maximum, not the half-max the cameo topic
% uses, and the difference is the data talking. Stress is a LEVEL on a
% compressed scale, not an unbounded volume: on the real 2018-Q2 panel
% Turkey scored 20 and the United States 13, so a half-max gate
% nominated four economies out of five, and the solver duly told a story
% in which the United States lost market access and Spain bailed it out.
% Three-quarters says "clearly the most stressed one", which is what the
% election is for.
protagonist(C) :- focalEconomy(C).
topStress(M)   :- M = #max{ N : stressWeight(_,N) }.
focalNominee(C) :- stressWeight(C,N), topStress(M), 4*N >= 3*M, country(C).
namedFocal :- focalEconomy(_).
someFocalNominee :- focalNominee(_).
1 { electedFocal(C) : focalNominee(C) } 1 :- not namedFocal, someFocalNominee.
protagonist(C) :- electedFocal(C).
:- focalEconomy(C), not country(C).
#show focalEconomy(@pddl(C)) : protagonist(C).

%% ---- roles: the antagonist (condition-gated election) ------------------
% the funding market is the standing candidate, and it qualifies when
% the protagonist actually depends on it: its access is already impaired,
% or its buffer is thin enough that a squeeze would bite. A peer that
% holds claims on the protagonist WITHOUT a partnership is the other
% nominee -- a creditor is not a friend.
antagonist(A) :- antagonistParty(A).
squeezed(C) :- holds2(F,_,C,0), confidenceRank(F,R), R >= 1.
squeezed(C) :- buffer(C,X,0), X <= thin_buffer.
% a credit boom is a vulnerability, not yet a squeeze -- but it is what
% the market can turn on, and a leveraged expansion has the funding
% market for an antagonist whether or not the spread has moved yet
squeezed(C) :- holds1("boom",C,0).
antagonistNominee(L) :- protagonist(F), institution(L), squeezed(F),
                        holds2(_,L,F,0).
antagonistNominee(B) :- protagonist(F), country(B), B != F,
                        holds2("exposed",B,F,0), not holds2("partners",B,F,0).
namedAntagonist :- antagonistParty(_).
someNominee :- antagonistNominee(_).
1 { electedAntagonist(A) : antagonistNominee(A) } :- not namedAntagonist, someNominee.
antagonist(A) :- electedAntagonist(A).
:- antagonistParty(_), not protagonist(_).
:- antagonistParty(C), protagonist(C).
#show antagonistParty(@pddl(A)) : antagonist(A).

%% ---- roles: the supporting cast (tie-gated election) -------------------
% who has skin in the game: a standing partnership, a swap line, or an
% exposure to the protagonist. The program provider is always eligible --
% that is what it is for.
supporter(A) :- supportParty(A).
supporterTie(B,F) :- holds2("partners",B,F,0).
supporterTie(B,F) :- holds2("partners",F,B,0).
supporterTie(B,F) :- holds2("swap_line",B,F,0).
supporterTie(B,F) :- holds2("exposed",B,F,0).
supporterNominee(B) :- protagonist(F), country(B), B != F, supporterTie(B,F),
                       not antagonist(B).
supporterNominee(I) :- protagonist(_), institution(I), not antagonist(I),
                       not marketParty(I).
namedSupport :- supportParty(_).
{ electedSupporter(B) : supporterNominee(B) } :- not namedSupport.
supporter(B) :- electedSupporter(B).
:- supportParty(_), not protagonist(_).
:- supportParty(C), protagonist(C).
:- supporter(C), antagonist(C).
#show supportParty(@pddl(B)) : supporter(B).

% the market is the institution that carries a confidence rung; the
% program provider is the one that does not. Derived, not named, so a
% board with a different institutional cast still sorts itself.
marketParty(L) :- institution(L), holds2(F,L,_,0), confidenceRank(F,_).

#show drivenBy/2.

%% ========================================================================
#program step(t).

%% ---- interface fills at the beat's state -------------------------------
buffer(C,X,t)   :- numval(variable(("buffer",C)), X, t).
capacity(C,X,t) :- buffer(C,X,t).
tie(S,T,t) :- holds2(F,S,T,t), tieRel(F).
tie(S,T,t) :- holds2(F,T,S,t), tieRel(F).
stanceAt(L,C,R,t) :- holds2(F,L,C,t), confidenceRank(F,R).
pressureStanding(L,C,t) :- holds2("wary",L,C,t).
pressureStanding(L,C,t) :- holds2("shut_out",L,C,t).
pressureStanding(L,C,t) :- holds2("in_default",L,C,t).
pressureStanding(C,L,t) :- holds1("controls",C,t), institution(L).

% directed := the actor-on-actor projection. Both event2 and event3
% schemas put the actor first and the counterpart second (the third
% argument of reprice_peer is the SOURCE of the contagion, of attack_peg
% the anchor), so one pair of rules covers the whole domain bar the two
% exempt classes.
dyad(N,S,T,t) :- event2(N,S,T,t), agent(S), agent(T), not dyadExempt(N).
dyad(N,S,T,t) :- event3(N,S,T,_,t), agent(S), agent(T), not dyadExempt(N).
directed(N,S,T,t) :- dyad(N,S,T,t).

% the beats, sorted by register, for everything below
escBeat(S,T,t)    :- dyad(N,S,T,t), ladderLevel(N,L), L >= 1.
reliefBeat(S,T,t) :- dyad(N,S,T,t), reliefClass(N).
signalBeat(S,T,t) :- dyad(N,S,T,t), signalClass(N).
concilBeat(S,T,t) :- reliefBeat(S,T,t).
concilBeat(S,T,t) :- signalBeat(S,T,t).

% the country a beat is ABOUT, for the unary authority classes -- the
% macroprudential and crisis-response moves have no counterpart, so the
% dyadic machinery cannot see them at all
authorityBeat(N,C,t) :- event1(N,C,t).

%% ================== conciliation: the driver menu =======================
% The engine's thaw_from_nowhere charges any conciliatory beat with no
% driven(S,T,t) behind it. WHAT COUNTS AS A REASON FOR CONFIDENCE TO
% COME BACK is irreducibly topical -- it is the substance of this topic
% and the largest single thing the engine could not supply -- so the
% whole menu lives here. Each driver also writes a drivenBy ledger
% entry, which is what later becomes the sentence's opening clause.

driven(S,T,t) :- concilBeat(S,T,t), macrofinDriver(S,T,t,_).
drivenBy(t,R) :- concilBeat(S,T,t), macrofinDriver(S,T,t,R).

% THE COUNTRY A CONCILIATORY BEAT CONCERNS. Either end of the pair can
% be the country whose condition supplies the reason: the market
% conciliating a sovereign reads the sovereign's books, and a sovereign
% signalling to the market reads its own. Getting this wrong is not a
% missing driver, it is a whole missing HALF of the menu -- every reason
% below silently stops existing for one of the two directions, and the
% sovereign's own moves come back charged as unmotivated.
concerns(S,T,t,T) :- concilBeat(S,T,t), country(T).
concerns(S,T,t,S) :- concilBeat(S,T,t), country(S).

% --- it was asked for, on terms ------------------------------------------
% a programme granted to a country that requested one, with the
% conditionality standing on the record, is motivated BY that request:
% the reason a lender of last resort lends is that it was asked and got
% terms. Without this the gate charged every programme 5 for being
% unmotivated, which is the one relief class that is motivated by
% construction. (Nothing is let through: relief to a country under no
% pressure at all is still coher's `unforced_rescue`, at 8.)
macrofinDriver(S,T,t,asked_on_terms(T)) :- concilBeat(S,T,t),
    event2("grant_program",S,T,t), holds2("adjustment_demanded",S,T,t-1).

% --- the official sector is standing behind it ---------------------------
% a program in force, with the conditionality already met: the strongest
% reason on the menu, and the one IMF programs exist to produce
macrofinDriver(S,T,t,program_complied(I)) :- concerns(S,T,t,C),
    holds2("program",I,C,t-1), complied(C,I,TT), TT < t.
macrofinDriver(S,T,t,program_in_force(I)) :- concerns(S,T,t,C),
    holds2("program",I,C,t-1), institution(I).

% --- somebody is backstopping it ----------------------------------------
% a standing swap line from the reserve-currency issuer: the cheapest
% exit on the board, and the one almost nobody can open
macrofinDriver(S,T,t,backstopped(A)) :- concerns(S,T,t,C),
    holds2("swap_line",A,C,t-1), holds1("anchor",A,t-1), A != C.
% a peer's bilateral line already extended
macrofinDriver(S,T,t,peer_support(A)) :- concerns(S,T,t,C),
    bilateral(A,C,TT), TT < t, A != S.

% --- the country did the work -------------------------------------------
% credible adjustment: the policy rate was raised and held, or the
% macroprudential stance was tightened and not since reversed
macrofinDriver(S,T,t,tightened(C)) :- concerns(S,T,t,C),
    holds1("tightened_money",C,t-1).
macrofinDriver(S,T,t,macropru_tightened(C)) :- concerns(S,T,t,C),
    mpTightenAt(C,F,TT), TT < t, not loosenedSince(C,F,TT,t).
% the buffers were REBUILT -- which means they went up, not merely that
% they are above a line. Stated as a level, this driver fired for every
% economy whose opening buffer already cleared the bar, so a grounded
% board on which most of the panel opens at exactly `solid_buffer` had
% the market lending again in beat 1 for no reason at all. A driver that
% is true at the open is not a reason for anything to change.
macrofinDriver(S,T,t,buffers_rebuilt(C)) :- concerns(S,T,t,C),
    buffer(C,X,t-1), buffer(C,X0,0), X > X0, X >= solid_buffer.
% it paid a maturity through the squeeze -- the strongest signal a
% sovereign can send, and it costs it real reserves.
%
% NOT a reason for the same country to pay AGAIN: having paid before is
% a reason for the market to lend, not a reason to keep paying, and
% without the guard the narrator produced "Borvia having paid through
% the squeeze, Borvia pays the maturity through".
macrofinDriver(S,T,t,paid_through(C)) :- concerns(S,T,t,C),
    event2("honour_debt",C,_,TT), TT < t, not event2("honour_debt",C,_,t).

% --- the rescuer's own book ----------------------------------------------
% a peer whose banks hold claims on a squeezed country has a reason to
% help it that needs no altruism: its own balance sheet. This is the
% self-interested half of contagion — the same exposure that transmits
% the crisis is what motivates the rescue — and it is read straight off
% the claims matrix, so on a grounded board it fires for exactly the
% creditors the data says are on the hook.
%
% Note what it does NOT license: a peer with no claims on the squeezed
% country still finds nothing on the menu, and pays the gate. Being
% somebody's friend is not, by itself, a reason to hand them money.
macrofinDriver(S,T,t,own_book(S,T)) :- reliefBeat(S,T,t), country(S), country(T),
    holds2("exposed",S,T,t-1), squeezedAt(T,t-1).

% --- the squeeze is itself the reason ------------------------------------
% a sovereign under pressure does not need a further motive to signal
% good faith: the pressure IS the motive, and this is the one driver
% that belongs to the conciliator rather than to its counterpart. Only
% the cheaper SIGNAL classes get it -- being squeezed is a reason to pay
% a maturity through, never a reason for somebody else to hand over
% money, which is what unforced_rescue exists to price.
macrofinDriver(S,T,t,under_pressure(S)) :- signalBeat(S,T,t), country(S),
    squeezedAt(S,t-1).

% --- the overhang cleared -----------------------------------------------
macrofinDriver(S,T,t,overhang_cleared(C)) :- concerns(S,T,t,C),
    holds1("restructured",C,t-1).
macrofinDriver(S,T,t,banks_recapitalized(C)) :- concerns(S,T,t,C),
    holds1("recapitalized",C,t-1).
macrofinDriver(S,T,t,crisis_resolved(C)) :- concerns(S,T,t,C),
    holds1("resolved",C,t-1).
% a blanket guarantee stops a run, whatever it costs later
macrofinDriver(S,T,t,guarantee_standing(C)) :- concerns(S,T,t,C),
    holds1("guaranteed",C,t-1).
% the peg went, and with it the thing the market was attacking
macrofinDriver(S,T,t,peg_abandoned(C)) :- concerns(S,T,t,C),
    holds1("devalued",C,t-1).

% --- the weather changed -------------------------------------------------
% the peer whose crisis started the contagion resolved its own
macrofinDriver(S,T,t,peer_resolved(P)) :- concerns(S,T,t,C),
    repricedFor(S,C,P,TT), TT < t, holds1("resolved",P,t-1).
% the reserve-currency issuer eased: global funding conditions loosened
% for everybody, which is a reason that has nothing to do with T at all
macrofinDriver(S,T,t,global_easing(A)) :- concilBeat(S,T,t),
    holds1("anchor",A,t-1), holds1("eased_money",A,t-1), A != T.

% --- the story's own thread ----------------------------------------------
% the market already stepped back once on this pair, and nothing since
% reopened the squeeze: a channel, once open, stays a reason
escBetween(S,T,TT,t) :- escBeat(S,T,TM), TM > TT, TM < t, concilBeat(S,T,TT).
macrofinDriver(S,T,t,own_thread(S,T)) :- concilBeat(S,T,t),
    concilBeat(S,T,TT), TT < t, not escBetween(S,T,TT,t).

% the bookkeeping the drivers above read
complied(C,I,t) :- event2("comply_conditionality",C,I,t).
bilateral(A,C,t) :- event2("extend_bilateral",A,C,t).
repricedFor(L,C,P,t) :- event3("reprice_peer",L,C,P,t).
mpTightenAt(C,F,t) :- mpDirection(N,tighten), authorityBeat(N,C,t), mpFamily(N,F).
mpLoosenAt(C,F,t)  :- mpDirection(N,loosen),  authorityBeat(N,C,t), mpFamily(N,F).
% "tightened at TS and not reversed since" -- TS is bound by the
% tightening beat itself, never by the comparison alone
loosenedSince(C,F,TS,t) :- mpTightenAt(C,F,TS), mpLoosenAt(C,F,TM),
                           TM > TS, TM < t.

% the premise is a driver like any other (the engine owns the posit
% choice, the necessity minimize and the coverage floor)
premiseDriver(S,T,private_assurance(S,T),t) :- concilBeat(S,T,t),
                                        posit(private_assurance(S,T)).
premiseDriver(S,T,supervisory_forbearance(T),t) :- concilBeat(S,T,t),
                                        posit(supervisory_forbearance(T)).
premiseDriver(S,T,hidden_losses(T),t) :- escBeat(S,T,t), posit(hidden_losses(T)).
premiseDriver(S,T,deposit_flight(T),t) :- escBeat(S,T,t), posit(deposit_flight(T)).
driven(S,T,t) :- premiseDriver(S,T,_,t), concilBeat(S,T,t).
drivenBy(t,A)  :- premiseDriver(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise.
% If the losses were hidden, the system cannot have been sound enough
% to resolve without ever recapitalizing; if a line was privately
% promised, the promiser cannot then squeeze the promisee.
:- posit(hidden_losses(C)), event1("resolve_crisis",C,_), not everRecapitalized(C).
:- posit(private_assurance(A,C)), escBeat(A,C,_).
:- posit(supervisory_forbearance(C)), event1("tighten_capital",C,_).
everRecapitalized(C) :- rescueClass(N), authorityBeat(N,C,_).

%% ==================== coherence: the coher family =======================
% a move needs something to stand on.

% a blanket guarantee written against fiscal space that is already tight:
% the state promises what it visibly cannot pay, and the promise is worth
% what the state is worth. Ireland, September 2008.
implausibility(coher, unbacked_guarantee(C), t, 6) :-
    event1("guarantee_deposits_tight",C,t).

% money handed to a country under no pressure at all. This topic's
% version of capitulation: relief is a response to a squeeze, and where
% there is no squeeze there is nothing to respond to.
squeezedAt(C,t) :- holds2(F,_,C,t), confidenceRank(F,R), R >= 1.
squeezedAt(C,t) :- holds1("in_crisis",C,t).
squeezedAt(C,t) :- holds1("strained",C,t).
squeezedAt(C,t) :- buffer(C,X,t), X <= thin_buffer.
implausibility(coher, unforced_rescue(N,S,T), t, 8) :-
    dyad(N,S,T,t), reliefClass(N), country(T), not squeezedAt(T,t-1).

% releasing the countercyclical buffer into an open credit gap. The
% buffer is released in a downturn; releasing it into a boom is doing
% the instrument backwards.
implausibility(coher, release_into_boom(C), t, 6) :-
    event1("release_capital",C,t), holds1("boom",C,t-1).

% loosening borrower limits into a system already under strain
implausibility(coher, loosen_into_strain(C), t, 5) :-
    event1("loosen_borrower",C,t), squeezedAt(C,t-1).

% two countries lending each other money inside one window. That is not
% two rescues, it is a wash -- and it reads as one, which is why the
% repetition family cannot catch it: A lending to B and B lending to A
% are genuinely different acts, so `retold` is right to stay silent and
% something has to say that the PAIR is absurd.
implausibility(coher, circular_rescue(A,C), t, 6) :-
    event2("extend_bilateral",A,C,t), bilateral(C,A,TT), TT < t.

%% ===================== dynamics: the dynam family =======================
% the sequence has to hold together.

% policy whipsaw: reversing an instrument family inside two beats. The
% iMaPP-shaped charge -- and the reason it is judged within a family is
% that tightening capital while loosening borrower limits is a policy
% mix, not a reversal.
implausibility(dynam, policy_whipsaw(C,F), t, 4) :-
    authorityBeat(N,C,t), mpFamily(N,F), mpDirection(N,D1),
    authorityBeat(N2,C,TT), mpFamily(N2,F), mpDirection(N2,D2),
    D1 != D2, TT >= t-2, TT < t.

% guaranteeing the deposits and then freezing them. The sequence that
% destroys the guarantee -- whatever the freeze was meant to buy, it
% costs the state the only promise it had left.
guaranteedAt(C,t) :- guaranteeClass(N), authorityBeat(N,C,t).
implausibility(dynam, guarantee_then_freeze(C), t, 6) :-
    event1("freeze_deposits",C,t), guaranteedAt(C,TT), TT < t.

% spending reserves on a defence and abandoning the peg two beats later
% with the reserves still there. Devaluing AFTER the reserves are gone is
% the ordinary story; devaluing while they are not is the whipsaw.
implausibility(dynam, defend_then_devalue(C), t, 5) :-
    event2("devalue",C,_,t), event2("intervene_fx",C,_,TT), TT >= t-2, TT < t,
    buffer(C,X,t-1), X > thin_buffer.

% relief withdrawn almost as soon as it was given
implausibility(dynam, relief_reversed(S,T), t, 6) :-
    escBeat(S,T,t), ladderLevel(N,L), dyad(N,S,T,t), L >= 2,
    reliefBeat(S,T,TT), TT >= t-3, TT < t.

% controls slapped on and lifted inside the window
implausibility(dynam, controls_flip(C), t, 4) :-
    event2("lift_controls",C,_,t), event2("impose_controls",C,_,TT),
    TT >= t-2, TT < t.

%% =================== rationality: the rational family ==================
% actors act in their own interest.

% the minnow bankrolling the whale: a peer extending a line to a country
% with a bigger buffer than its own
implausibility(rational, upstream_rescue(A,C), t, 7) :-
    event2("extend_bilateral",A,C,t), buffer(A,XA,t-1), buffer(C,XC,t-1),
    XA <= XC.

% lending into a default nobody has restructured. The market can forgive
% a restructuring; it cannot forgive a default that is still open.
implausibility(rational, lend_into_default(L,C), t, 6) :-
    dyad(N,L,C,t), reliefClass(N), holds2("in_default",L,C,t-1),
    not holds1("restructured",C,t-1).

% defending a currency while the banking system is on fire: every point
% of reserves spent on the peg is a point not spent on the banks
implausibility(rational, defend_over_banks(C), t, 5) :-
    event2("intervene_fx",C,_,t), holds1("in_crisis",C,t-1).

% recapitalizing out of reserves while shut out of the market, with no
% program behind it -- spending the last of the buffer with no way to
% replace it
implausibility(rational, spend_the_last(C), t, 4) :-
    rescueClass(N), authorityBeat(N,C,t), holds2("shut_out",_,C,t-1),
    not holds2("program",_,C,t-1).

% raising rates into a banking crisis. It happens -- a currency under
% attack leaves little choice -- so this is priced, not forbidden, and
% priced low.
implausibility(rational, hike_into_crisis(C), t, 3) :-
    event1("hike_rate",C,t), holds1("in_crisis",C,t-1),
    not pegAt(C,t-1).
pegAt(C,t) :- holds2("pegged",C,_,t).

%% ================ macro-finance doctrine: the doctrine family ===========
% Named theories about money and banking. There is no domain-independent
% analogue of any of these -- the engine cannot host them without
% pretending a generality it does not have -- so they stay topical,
% entire, with the citation in the comment. This is the direct
% counterpart of the cameo topic's IR-doctrine family.

% the impossible trinity (Mundell 1963, Fleming 1962): a fixed exchange
% rate, free capital movement and an independent monetary policy. Pick
% two. Moving the policy rate while holding a peg with an open account is
% picking three.
implausibility(doctrine, trilemma(C), t, 5) :-
    mpFamily(N,rate), authorityBeat(N,C,t),
    holds2("pegged",C,_,t-1), holds1("open_account",C,t-1).

% original sin (Eichengreen & Hausmann 1999): devaluation is relief only
% if the debt is in your own currency. Where it is not, the devaluation
% enlarges the debt in the act of easing the trade balance.
implausibility(doctrine, original_sin(C), t, 4) :-
    event2("devalue",C,_,t), holds1("fx_debt",C,t-1).

% the diabolic loop (Brunnermeier et al. 2016): a sovereign that
% recapitalizes banks holding its own paper does not remove the risk,
% it relocates it -- and doing so while itself shut out of the market
% is the loop closing.
implausibility(doctrine, diabolic_loop(C), t, 5) :-
    rescueClass(N), authorityBeat(N,C,t), holds2("shut_out",_,C,t-1).

% Bagehot's rule (Lombard Street, 1873): lend freely, at a penalty rate,
% against good collateral -- to solvent institutions. Support to a system
% that is in crisis and has not been recapitalized is not liquidity
% support; it is an unacknowledged recapitalization.
implausibility(doctrine, bagehot(C), t, 4) :-
    event1("provide_liquidity",C,t), holds1("in_crisis",C,t-1),
    not holds1("recapitalized",C,t-1).

% moral hazard: an unconditional backstop to a country that has not
% adjusted. The classic objection to the lender of last resort, and the
% reason conditionality exists.
adjusted(C,t) :- holds1("tightened_money",C,t).
adjusted(C,t) :- mpDirection(N,tighten), authorityBeat(N,C,TT), TT <= t.
adjusted(C,t) :- holds1("restructured",C,t).
implausibility(doctrine, moral_hazard(A,C), t, 4) :-
    event2("open_swap_line",A,C,t), holds1("in_crisis",C,t-1), not adjusted(C,t-1).
implausibility(doctrine, moral_hazard(A,C), t, 4) :-
    event2("extend_bilateral",A,C,t), holds1("in_crisis",C,t-1), not adjusted(C,t-1).

% time inconsistency (Kydland & Prescott 1977): the announced tightening
% abandoned as soon as it started to hurt. The credibility problem, and
% the reason the announcement was worth anything in the first place.
implausibility(doctrine, time_inconsistency(C), t, 5) :-
    mpDirection(N,loosen), mpFamily(N,rate), authorityBeat(N,C,t),
    mpDirection(N2,tighten), mpFamily(N2,rate), authorityBeat(N2,C,TT),
    TT >= t-2, TT < t.

% NOT charged, deliberately: a devaluation alongside a banking crisis.
% Twin crises are the DOCUMENTED pattern (Kaminsky & Reinhart 1999), not
% an implausibility -- charging the co-occurrence would price the
% empirical regularity as a mistake. Noted because its absence is a
% judgement, not an oversight.

%% ========================================================================
#program check(t).

%% ---- the budget pools (the engine caps each; freq scales with t) -------
poolCap(p_coher,    b_coher,      t) :- query(t).
poolCap(p_dynam,    b_dynam,      t) :- query(t).
poolCap(p_rational, b_rational,   t) :- query(t).
poolCap(p_freq,     b_freq + 2*t, t) :- query(t).
poolCap(p_motive,   b_motive,     t) :- query(t).
poolCap(p_doctrine, b_doctrine,   t) :- query(t).

%% ---- dynam charges judged at the horizon -------------------------------
% a squeeze nobody ever answered. The market moved on the sovereign and
% the sovereign never moved back, never adjusted, never got help -- a
% story where one side simply acts on the other is not a story.
answeredSqueeze(S,T,TT) :- query(t), escBeat(S,T,TT), dyad(_,T,S,TM), TM > TT.
answeredSqueeze(S,T,TT) :- query(t), escBeat(S,T,TT), country(T),
                           authorityBeat(_,T,TM), TM > TT.
implausibility(dynam, dangling(S,T), TT, 5) :-
    query(t), escBeat(S,T,TT), agent(S), country(T),
    not answeredSqueeze(S,T,TT).

% the window closes with the deposits still frozen. A freeze is a
% weekend measure; a story that leaves one standing at the close has
% not finished.
implausibility(dynam, still_frozen(C), t, 3) :-
    query(t), holds1("frozen",C,t).

%% ---- coher charge judged at the horizon --------------------------------
% the crisis never answered at all: the system ends in crisis and the
% authority never did one thing about it
respondedTo(C) :- query(t), rescueClass(N), authorityBeat(N,C,_).
respondedTo(C) :- query(t), guaranteeClass(N), authorityBeat(N,C,_).
respondedTo(C) :- query(t), event1("provide_liquidity",C,_).
respondedTo(C) :- query(t), holds2("program",_,C,t).
implausibility(coher, crisis_ignored(C), t, 5) :-
    query(t), holds1("in_crisis",C,t), not respondedTo(C).

%% ---- the supporting cast's ticket and bid ------------------------------
% an elected supporter must actually help: a supporter that never moves
% for the protagonist is not a supporter, and the telling is infeasible.
helped(B,F) :- query(t), concilBeat(B,F,_).
helped(B,F) :- query(t), dyad(_,B,F,_), reliefClass(_).
helped(I,F) :- query(t), event2("grant_program",I,F,_).
:- query(t), supporter(B), protagonist(F), not helped(B,F).
% ...and a supporter that moves seriously AGAINST the protagonist is not
% a supporter either
:- query(t), supporter(B), protagonist(F), escBeat(B,F,_).
#maximize { 3@3,B : supporter(B), protagonist(F), helped(B,F) }.

%% ---- diversity features: the topic's tonal axes ------------------------
% Pure read-out. Each axis is classified FREE (the objective stack is
% indifferent to it above the @-1 tiebreak) / CONTESTED (a story tier has
% a real preference), the same discipline features.lp uses.
featureAxis(tightening_beats; loosening_beats; net_confidence_drift;
            opening_condition; terminal_condition).

beatDirection(TT,tighten) :- authorityBeat(N,_,TT), mpDirection(N,tighten).
beatDirection(TT,loosen)  :- authorityBeat(N,_,TT), mpDirection(N,loosen).

% [FREE] how much of the telling is the authority leaning against the wind
feature(tightening_beats, N) :- query(t), N = #count{ TT : beatDirection(TT,tighten) }.
% [FREE] ...and leaning with it
feature(loosening_beats, N)  :- query(t), N = #count{ TT : beatDirection(TT,loosen) }.

% [CONTESTED @1] where confidence ended up, netted over the board
feature(net_confidence_drift, V) :- query(t),
    U = #count{ S,T,TT : upshift(S,T,TT) },
    D = #count{ S,T,TT : downshift(S,T,TT) }, V = U - D.

% [FREE] the domestic condition the window opened and closed on
conditionRung("calm"). conditionRung("boom"). conditionRung("strained").
conditionRung("in_crisis"). conditionRung("resolved").
feature(opening_condition, R)  :- query(t), protagonist(F), conditionRung(R),
                                  holds1(R,F,0).
feature(terminal_condition, R) :- query(t), protagonist(F), conditionRung(R),
                                  holds1(R,F,t).

%% ---- diversity features: the analyst axes ------------------------------
% The four questions an analyst actually asks of a crisis scenario, each
% mapping onto a named question in the literature. The values NAME their
% participants, so the difference table stays readable even when the
% roles vary between tellings.
featureAxis(terminal_funding_state; resolution_mode; backstop_source;
            contagion_reach).

% [CONTESTED @1/@2] where the protagonist's market access stands at the
% close -- the crisis-resolution literature's first question
feature(terminal_funding_state, funding_open(F,L)) :- query(t),
    protagonist(F), holds2("funding_open",L,F,t), marketParty(L).
feature(terminal_funding_state, wary(F,L)) :- query(t),
    protagonist(F), holds2("wary",L,F,t), marketParty(L).
feature(terminal_funding_state, shut_out(F,L)) :- query(t),
    protagonist(F), holds2("shut_out",L,F,t), marketParty(L).
feature(terminal_funding_state, in_default(F,L)) :- query(t),
    protagonist(F), holds2("in_default",L,F,t), marketParty(L).

% [CONTESTED @2] HOW it closed. Ranked by what the resolution COST,
% not by when it happened: a country that restructures its debt and then
% regains access closed by restructuring, and the market's subsequent
% change of heart is the consequence, not the resolution. Ranking by
% recency instead -- the obvious first cut -- reported "market reopened"
% for four tellings out of five and hid the restructuring, the
% devaluation and the controls that actually did the work. The axis
% exists to tell an analyst how a scenario ended; an axis that answers
% "the market came back" for every path answers nothing.
resolutionRank(restructuring(F),   7) :- protagonist(F).
resolutionRank(nationalization(F), 6) :- protagonist(F).
resolutionRank(devaluation(F),     5) :- protagonist(F).
resolutionRank(recapitalization(F),4) :- protagonist(F).
resolutionRank(capital_controls(F),3) :- protagonist(F).
resolutionRank(program(I,F),       2) :- protagonist(F), institution(I).
resolutionRank(market_reopened(F), 1) :- protagonist(F).

resolutionAt(restructuring(F)) :- query(t), protagonist(F),
    overhangClass(N), event2(N,F,_,_).
resolutionAt(nationalization(F)) :- query(t), protagonist(F),
    event1("nationalize",F,_).
resolutionAt(recapitalization(F)) :- query(t), protagonist(F),
    event1("recapitalize",F,_).
resolutionAt(recapitalization(F)) :- query(t), protagonist(F),
    event1("recapitalize_tight",F,_).
resolutionAt(devaluation(F)) :- query(t), protagonist(F),
    event2("devalue",F,_,_).
resolutionAt(capital_controls(F)) :- query(t), protagonist(F),
    event2("impose_controls",F,_,_).
resolutionAt(program(I,F)) :- query(t), protagonist(F),
    event2("grant_program",I,F,_).
resolutionAt(market_reopened(F)) :- query(t), protagonist(F),
    event2("resume_lending",_,F,_).

costlierResolution(R) :- resolutionAt(R), resolutionAt(R2),
                         resolutionRank(R,K), resolutionRank(R2,K2), K2 > K.
feature(resolution_mode, M)    :- query(t), resolutionAt(M),
                                  not costlierResolution(M).
feature(resolution_mode, none) :- query(t), protagonist(_), not resolutionAt(_).

% [CONTESTED @2] who stood behind it, and how deep: none < domestic <
% swap < program < bilateral is NOT a ranking of generosity but of how
% far outside the country the money came from
backstopAt(1,domestic(F),TT) :- query(t), protagonist(F),
    event1("provide_liquidity",F,TT).
backstopAt(2,swap(A,F),TT)   :- query(t), protagonist(F),
    event2("open_swap_line",A,F,TT).
backstopAt(3,bilateral(A,F),TT) :- query(t), protagonist(F),
    event2("extend_bilateral",A,F,TT).
backstopAt(4,program(I,F),TT) :- query(t), protagonist(F),
    event2("grant_program",I,F,TT).
deeperBackstop(D)  :- backstopAt(D,_,_), backstopAt(D2,_,_), D2 > D.
deepestBackstop(D) :- backstopAt(D,_,_), not deeperBackstop(D).
feature(backstop_source, V)    :- query(t), deepestBackstop(D), backstopAt(D,V,_).
feature(backstop_source, none) :- query(t), protagonist(_), not deepestBackstop(_).

% [FREE] how far the trouble travelled: distinct peers the market
% repriced on somebody else's account
feature(contagion_reach, N) :- query(t),
    N = #count{ C : repricedFor(_,C,_,_) }.
