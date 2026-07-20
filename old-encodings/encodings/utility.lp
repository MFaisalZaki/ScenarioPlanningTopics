%% utility.lp — rational actors: interests price the telling.
%%
%% WHAT IT DOES: gives every country a utility — an analyst-provided
%% weighted sum over what the world state says about it — and
%% penalizes IRRATIONALITY, judged by the CAMPAIGN, not the beat: a
%% beat that leaves its own initiator worse off counts against the
%% story in proportion to the loss, UNLESS the initiator ends the
%% window at or above where it began it. Nations invest in
%% conflict — the mobilization that buys next week's leverage is
%% forgiven when the story pays it back; the campaign that never
%% pays is not. Unforgiven
%% self-harm is priced, and past the irrationalityMax cap
%% (defaults.lp) FORBIDDEN — the rational-actor sibling of the
%% realism floors. The realism envelope says what the news could
%% support; utility says what makes sense for the one doing it — a
%% convincing narrative is both. The rival_economy feature is what
%% lets coercion be rational — hurting a hostile rival's economy
%% counts FOR the actor, so sanctions and war can pay their way when
%% the analyst's weights say the rivalry is worth it.
%%
%% Beside the state ledger, three prices the state cannot carry:
%% BACKDOWN — de-escalating a dyad the actor itself escalated
%% earlier in the story costs standing (the audience cost: without
%% it every standoff rationally collapses at once, since stepping
%% down always improves the state ledger); DIVERSION — while a
%% country's own street is in unrest, holding an external
%% rival-or-worse dyad pays (diversionary relief: the embattled
%% government that points the street outward is rational, not merely
%% tolerated), flat per beat and held under the unrest weight so
%% fomenting one's own unrest never pays; and UNANSWERED AGGRESSION
%% — a war act told against a country and never answered by the
%% window's edge prices the victim's silence (absorbing is sometimes
%% the move: priced, never forbidden). Their weights are standing
%% defaults (defaults.lp) — the estimator learns state preferences
%% from revealed choice and cannot see story history — with
%% countryWeight overrides like any feature.
%%
%% And MOTIVES: directed end-state stakes, motive(C, V, W) facts
%% dumped from task.motive_record — standing wars and sanctions read
%% off the board, what the window's news is about (GKG themes), and
%% the grounder's curated table. Each country's stakes are scored at
%% the opening and at the close (motiveAt/3), and the difference
%% rides the campaign judgment and the ledger: a war that keeps the
%% occupation pays for its beats, and losing a stake breaks a story
%% the state features alone would call even. Affiliative stakes
%% (partners, allied — stakeTie) also price CONDUCT: escalating
%% against a counterparty you are playing for costs the stake's
%% worth per beat (stakeViolation — the escalatory sibling of the
%% backdown cost). This is where WHO WANTS
%% WHAT enters — the weighted features above are dispositions,
%% common to everyone; motives are directed and particular.
%%
%% HOW: utilAt(C, t, U) sums the weighted features over holds at t
%% (duplicated for t = 0, the opening state, like shapes.lp's
%% tracking); the initiator of each beat is its first parameter — the
%% same convention the news scoring uses, so population groups
%% "initiate" protests and domestic eruptions go unpenalized here.
%% selfHarm/2 keeps the raw per-beat ledger in the step part; the
%% check part forgives the beats whose campaign recovered and prices
%% (and caps) the rest. Every penalty lands at priority 0, the
%% bottom of the stack — below breadth (focal.lp, priority 2) and
%% the tightest-telling beat minimum (pacing.lp, priority 1): the
%% widest admissible story, in the fewest beats, at the most rational
%% telling. The end-of-story ledger (utilityShift/2, #shown) reports
%% who won and lost the window; irrationality/2, backdownAt/2 and
%% unansweredAggression/1 are #shown beside it, so a told story
%% explains its own prices.
%%
%% FEATURES (weights per country — the pooled default enters as
%% defaultWeight/2, per-country overrides as countryWeight/3, dumped
%% from the utilities weights JSON; the merge happens here):
%%   economy        per point of the economy fluent
%%   partners / allied            per standing tie
%%   tense_dyad / hostile_dyad / war_dyad   per dyad at that level
%%   sanctioned     per sanctions regime on the country
%%   threatened     per force posture aimed at it (cameo-v10+)
%%   unrest         per active street state (discontent, protesting,
%%                  uprising — deeper unrest counts more states)
%%   rival_economy  per point of a hostile-or-worse rival's economy
%%                  (weight it NEGATIVE: the rival's strength is your
%%                  loss, so grinding it down is your gain)
%%   diversion      flat while unrest and a rival-or-worse dyad
%%                  coincide (positive: the street pointed outward;
%%                  standing default from defaults.lp)
%%   backdown       per de-escalation of a self-escalated dyad
%%                  (NEGATIVE: an audience cost, priced per beat
%%                  outside the state ledger; standing default from
%%                  defaults.lp)
%%
%% REQUIRES: costPair from realism.lp — and observable/mutualEvent,
%% its news-feed table, for the war-act reading; ladder/1 from
%% report.lp and rank/2 from shapes.lp (the files always load
%% together); eventName/actionBase from soundness.lp; holds/numval/
%% has from the base encoding and task facts; irrationalityMax/
%% backdownWeight/diversionWeight/unansweredWeight from defaults.lp.
%% ENABLED BY: defaultWeight/2 / countryWeight/3 facts
%% (ground(utilities=FILE)); inert without them. motive/3 facts
%% sharpen the campaign judgment and the ledger — dumped on every
%% grounding, priced only when the weights are on.

#program base.

#defined defaultWeight/2.
#defined countryWeight/3.
#defined motive/3.
#defined irrationalityMax/1.
#defined backdownWeight/1.
#defined diversionWeight/1.
#defined unansweredWeight/1.

% each country's profile: its own weights where given, the pooled
% default for the rest
utilityWeight(C, F, W) :- countryWeight(C, F, W).
utilityWeight(C, F, W) :- has(C, type("country")), defaultWeight(F, W),
                          not countryWeight(C, F, _).
hasUtility :- utilityWeight(_, _, _).

% the history-priced features join the profile from their standing
% defaults (defaults.lp) — the estimator cannot learn them, so the
% analyst prices them; a countryWeight still overrides. (Gated on
% hasUtility, so the standing defaults alone never switch the
% machinery on)
utilityWeight(C, "backdown", W) :- hasUtility, has(C, type("country")),
                                   backdownWeight(W),
                                   not countryWeight(C, "backdown", _).
utilityWeight(C, "diversion", W) :- hasUtility, has(C, type("country")),
                                    diversionWeight(W),
                                    not countryWeight(C, "diversion", _).

% a weight must name a feature the encoding computes — a typo'd
% feature admits no story at all rather than silently pricing nothing
knownFeature("economy"). knownFeature("partners"). knownFeature("allied").
knownFeature("tense_dyad"). knownFeature("hostile_dyad").
knownFeature("war_dyad"). knownFeature("sanctioned").
knownFeature("threatened"). knownFeature("unrest").
knownFeature("rival_economy").
knownFeature("diversion"). knownFeature("backdown").
:- utilityWeight(_, F, _), not knownFeature(F).

% MOTIVES: directed end-state stakes (dumped from task.motive_record
% — the board's standing wars and sanctions, GKG themes, the curated
% table). motive(C, V, W) reads "C is playing for world variable V at
% worth W" (negative: playing against it); the stake is scored at the
% opening and at the close, and the difference joins the campaign
% judgment and the ledger below — so a war that keeps the occupation
% pays for its beats, and losing a stake breaks a story the state
% features alone would call even. A motive naming a variable the
% domain does not compile, or a non-country, admits no story
:- motive(_, V, _), not variable(V).
:- motive(C, _, _), not has(C, type("country")).

% each country's motive score of a state (empty sum = 0, so every
% country prices; small joins by construction — a handful of motive
% atoms against one holds each)
motiveAt(C, 0, M) :- hasUtility, has(C, type("country")),
    M = #sum { W, V : motive(C, V, W), holds(V, value(V, true), 0) }.

% the AFFILIATIVE stakes: a positive motive on these fluents reads
% "C wants good relations with B" — so escalating against B coerces
% the very relationship C is playing for, and the stake prices the
% beat (below). Adversarial stakes (occupies) imply no such thing
stakeTie("partners"). stakeTie("allied").
stakeWith(C, B, W) :- motive(C, variable((F, C, B)), W), W > 0,
                      stakeTie(F).
stakeWith(C, B, W) :- motive(C, variable((F, B, C)), W), W > 0,
                      stakeTie(F).

% the unrest states a government answers for
unrestState("discontent"). unrestState("protesting"). unrestState("uprising").

% hostile-or-worse: the rivals whose strength counts against you
rivalAt(C, B, 0) :- hasUtility,
    holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), 0).
rivalAt(C, B, 0) :- hasUtility,
    holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), 0).

% the street in aggregate — the diversion feature's gate
unrestAt(C, 0) :- hasUtility, unrestState(S),
    holds(variable((S, P, C)), value(variable((S, P, C)), true), 0).

% where every dyad stands, per beat — the backdown reading's own
% tracker (shapes.lp's levelAt is gated on hasShape, realism.lp's
% pairLevelAt on hasPriors; this file's gate must depend on neither)
uLevelAt(A, B, L, 0) :- hasUtility, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), 0).

% a country's utility of the opening state
utilAt(C, 0, U) :- hasUtility, has(C, type("country")),
    U = #sum {
        W * X, "economy" :
            utilityWeight(C, "economy", W),
            numval(variable(("economy", C)), X, 0);
        W, "partners", B :
            utilityWeight(C, "partners", W),
            holds(variable(("partners", C, B)), value(variable(("partners", C, B)), true), 0);
        W, "allied", B :
            utilityWeight(C, "allied", W),
            holds(variable(("allied", C, B)), value(variable(("allied", C, B)), true), 0);
        W, "tense", B :
            utilityWeight(C, "tense_dyad", W),
            holds(variable(("tense", C, B)), value(variable(("tense", C, B)), true), 0);
        W, "hostile", B :
            utilityWeight(C, "hostile_dyad", W),
            holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), 0);
        W, "war", B :
            utilityWeight(C, "war_dyad", W),
            holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), 0);
        W, "sanctioned", B :
            utilityWeight(C, "sanctioned", W),
            holds(variable(("sanctions", B, C)), value(variable(("sanctions", B, C)), true), 0);
        W, "threatened", B :
            utilityWeight(C, "threatened", W),
            holds(variable(("mobilized", B, C)), value(variable(("mobilized", B, C)), true), 0);
        W, "unrest", S :
            utilityWeight(C, "unrest", W), unrestState(S),
            holds(variable((S, P, C)), value(variable((S, P, C)), true), 0);
        W * X, "rival", B :
            utilityWeight(C, "rival_economy", W), rivalAt(C, B, 0),
            numval(variable(("economy", B)), X, 0);
        W, "diversion" :
            utilityWeight(C, "diversion", W), rivalAt(C, B, 0),
            unrestAt(C, 0)
    }.

#program step(t).

rivalAt(C, B, t) :- hasUtility,
    holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), t).
rivalAt(C, B, t) :- hasUtility,
    holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), t).

unrestAt(C, t) :- hasUtility, unrestState(S),
    holds(variable((S, P, C)), value(variable((S, P, C)), true), t).

uLevelAt(A, B, L, t) :- hasUtility, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).

% ...and of every beat's state (the same sum, one beat later)
utilAt(C, t, U) :- hasUtility, has(C, type("country")),
    U = #sum {
        W * X, "economy" :
            utilityWeight(C, "economy", W),
            numval(variable(("economy", C)), X, t);
        W, "partners", B :
            utilityWeight(C, "partners", W),
            holds(variable(("partners", C, B)), value(variable(("partners", C, B)), true), t);
        W, "allied", B :
            utilityWeight(C, "allied", W),
            holds(variable(("allied", C, B)), value(variable(("allied", C, B)), true), t);
        W, "tense", B :
            utilityWeight(C, "tense_dyad", W),
            holds(variable(("tense", C, B)), value(variable(("tense", C, B)), true), t);
        W, "hostile", B :
            utilityWeight(C, "hostile_dyad", W),
            holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), t);
        W, "war", B :
            utilityWeight(C, "war_dyad", W),
            holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), t);
        W, "sanctioned", B :
            utilityWeight(C, "sanctioned", W),
            holds(variable(("sanctions", B, C)), value(variable(("sanctions", B, C)), true), t);
        W, "threatened", B :
            utilityWeight(C, "threatened", W),
            holds(variable(("mobilized", B, C)), value(variable(("mobilized", B, C)), true), t);
        W, "unrest", S :
            utilityWeight(C, "unrest", W), unrestState(S),
            holds(variable((S, P, C)), value(variable((S, P, C)), true), t);
        W * X, "rival", B :
            utilityWeight(C, "rival_economy", W), rivalAt(C, B, t),
            numval(variable(("economy", B)), X, t);
        W, "diversion" :
            utilityWeight(C, "diversion", W), rivalAt(C, B, t),
            unrestAt(C, t)
    }.

% the initiator of each beat, by the same first-parameter convention
% the news pricing uses (population groups initiate protests, so
% domestic eruptions carry no rationality price)
actorOf(t, C) :- costPair(t, C, _), has(C, type("country")).

% a beat that leaves its own initiator worse off — the raw ledger;
% the check part forgives the beats whose campaign recovered and
% prices the rest
selfHarm(t, D) :- actorOf(t, C), utilAt(C, t-1, U0), utilAt(C, t, U1),
                  D = U0 - U1, D > 0.

% the beat's scored dyad in canonical order
scoredDyad(t, A, B) :- hasUtility, costPair(t, A, B), A < B.
scoredDyad(t, A, B) :- hasUtility, costPair(t, B, A), A < B.

% the actor raised its own scored dyad...
selfEscalated(C, A, B, t) :- actorOf(t, C), scoredDyad(t, A, B),
    uLevelAt(A, B, L1, t-1), uLevelAt(A, B, L2, t),
    rank(L1, R1), rank(L2, R2), R2 > R1.

% ...and later stepped the same dyad down: the audience cost, paid
% per beat and outside the state ledger (which rewards the
% step-down — that reward is exactly why standoffs need this price
% to persist)
backdown(t, C) :- actorOf(t, C), scoredDyad(t, A, B),
    uLevelAt(A, B, L1, t-1), uLevelAt(A, B, L2, t),
    rank(L1, R1), rank(L2, R2), R2 < R1,
    selfEscalated(C, A, B, T1), T1 < t.

#minimize { -W, t, "backdown" : backdown(t, C),
            utilityWeight(C, "backdown", W) }.

% ...and the stake-consistency price: the actor raised the ladder
% against a counterparty it holds an affiliative stake on — coercing
% the relationship it is playing for costs the stake's worth (the
% escalatory sibling of the backdown cost; priced, never forbidden —
% powers do strain relationships they value)
stakeViolation(t, B, W) :- selfEscalated(C, C, B, t), stakeWith(C, B, W).
stakeViolation(t, A, W) :- selfEscalated(C, A, C, t), stakeWith(C, A, W).

#minimize { W, t, B, "stake" : stakeViolation(t, B, W) }.

% a war act the news scores on the acting pair (root 19, directed —
% a mutual clash is already two-sided and needs no answer): the beat
% the target's silence is judged against, in the check part
aggression(t, A, B) :- hasUtility, eventName(t, N), actionBase(N, E),
                       observable(E, "19", "dyadic"), not mutualEvent(E),
                       costPair(t, A, B), has(A, type("country")),
                       has(B, type("country")), A != B.

#program check(t).

% ...and the close-of-window motive score, beside it
motiveAt(C, t, M) :- query(t), hasUtility, has(C, type("country")),
    M = #sum { W, V : motive(C, V, W), holds(V, value(V, true), t) }.

% the campaign judgment: a beat's loss is FORGIVEN when its
% initiator ends the window at or above where it BEGAN it — state
% features AND motive stakes together: a war that keeps the
% occupation pays for its beats, a story that loses a stake is not
% excused by an even state ledger. Investment reads rational exactly
% when the story pays the actor back; the campaign that never pays
% keeps its price, beat by beat. (Anchored at the opening state
% deliberately: utilAt(C, 0, U) and motiveAt(C, 0, M) are one ground
% fact per country, so this join stays small — anchoring at the
% pre-beat mark instead multiplies two choice-dependent aggregate
% value domains and chokes the solver on the cross product)
aheadAtClose(C) :- query(t), hasUtility,
                   utilAt(C, 0, U0), motiveAt(C, 0, M0),
                   utilAt(C, t, U1), motiveAt(C, t, M1),
                   U1 + M1 >= U0 + M0.
recovered(T) :- query(t), selfHarm(T, _), actorOf(T, C),
                aheadAtClose(C).
irrational(T, D) :- query(t), selfHarm(T, D), not recovered(T).

#minimize { D, T, "irrationality" : irrational(T, D) }.

% ...priced — and past the cap, FORBIDDEN: a campaign-sized loss
% nothing recovers is out, whatever breadth it buys
% (irrationalityMax, defaults.lp — per fact, so the tightest bound
% wins, like the realism floors)
:- irrational(_, D), irrationalityMax(M), D > M.

% the victim's silence: a war act never answered — no later beat its
% target initiates back on the aggressor — prices the telling
% (absorbing is sometimes the move: priced, never forbidden)
answeredAggression(T) :- query(t), aggression(T, A, B),
                         costPair(T2, B, A), T2 > T.
unansweredAggression(T) :- query(t), aggression(T, _, _),
                           not answeredAggression(T).

#minimize { W, T, "unanswered" : unansweredAggression(T),
            unansweredWeight(W) }.

% the ledger: who won and lost the window — motive stakes included —
% read off by the driver, shown in the task's dash spelling (@pddl,
% soundness.lp)
utilityShift(C, D) :- query(t), hasUtility,
                      utilAt(C, 0, U0), motiveAt(C, 0, M0),
                      utilAt(C, t, U1), motiveAt(C, t, M1),
                      D = (U1 + M1) - (U0 + M0), D != 0.
#show utilityShift(@pddl(C), D) : utilityShift(C, D).

% ...and the prices themselves, shown: which beats the telling paid
% for, and which stakes hold when the window closes (pure diagnosis,
% nothing joins on them)
#show irrationality(T, D) : irrational(T, D).
#show backdownAt(T, @pddl(C)) : backdown(T, C).
#show unansweredAggression/1.
#show stakeStrained(T, @pddl(B), W) : stakeViolation(T, B, W).
#show motiveMet(@pddl(C), V, W) : query(t), motive(C, V, W),
                                  holds(V, value(V, true), t).
