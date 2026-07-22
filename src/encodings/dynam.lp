%% dynam.lp -- realism family: escalation moves like a ladder.
%%
%% What it prices:
%%   ladder_jump    a war move with no conflict, prelude, or
%%                  standing pressure behind it
%%   flip_flop      re-escalating within two beats of a
%%                  de-escalation (either direction on the pair) or
%%                  of the pair's own mediation
%%   bad_faith      the pair's relation stepped down and back up
%%                  within three beats via quiet low-level moves
%%   truce_broken   a war-level move within three beats of a
%%                  ceasefire
%%   blitz_peace    a ceasefire signed the week the war began
%%   stutter        the same action twice in a row
%%   retold         the same event class on the same principals
%%                  twice anywhere in the story (direction-blind
%%                  for the symmetric classes: talks, ceasefire,
%%                  ties, and the mediation pair)
%%   dangling       a coercive move the target never answers (the
%%                  last two beats pay a reduced rate: the answer
%%                  may fall past the horizon)
%%   loaded_gun     forces still massed at the close on a pair the
%%                  story settled — the gun the peace stepped over
%%   drift_glut     net relation drift beyond what the record's own
%%                  churn admits (driftRate/2)
%%   see_saw        the same pair's relation reversing DIRECTION a
%%                  second time -- one reversal is a story arc,
%%                  every further one reads staged, however spaced
%%
%% Budget: b_dynam.

#const b_dynam    = 8.


#defined escalationLevel/2.

%% ========================================================================
#program base.

% the relation ladder's rungs, for drift tracking
ladderRank("neutral",0). ladderRank("tense",1). ladderRank("hostile",2). ladderRank("in_conflict",3).

%% ========================================================================
#program step(t).

% ladder motion, for the net-drift gate (ladderLevelAt at 0 comes from the
% same holds2 projection of the init)
ladderLevelAt(S,T,L,t) :- holds2(L,S,T,t), ladderRank(L,_).
ladderLevelAt(S,T,L,0) :- holds2(L,S,T,0), ladderRank(L,_).
downshift(S,T,t) :- ladderLevelAt(S,T,L1,t-1), ladderLevelAt(S,T,L2,t),
                    ladderRank(L1,R1), ladderRank(L2,R2), R2 < R1.
upshift(S,T,t)   :- ladderLevelAt(S,T,L1,t-1), ladderLevelAt(S,T,L2,t),
                    ladderRank(L1,R1), ladderRank(L2,R2), R2 > R1.

%% ---- dynam: escalation shape --------------------------------------------
prelude(S,T,t) :- dyad(N,S,T,TT), escalationLevel(N,L2), L2 >= 2, TT < t.
% standing pressure preludes only while LIVE (motive.lp's liveMark):
% a posture the pair's own settlement stepped over exempts nothing
prelude(S,T,t) :- liveMark("mobilized",S,T,t-1).
prelude(S,T,t) :- liveMark("sanctions",S,T,t-1).
implausibility(dynam, ladder_jump(N,S,T), t, 5) :-
    dyad(N,S,T,t), escalationLevel(N,4),
    not holds2("in_conflict",S,T,t-1), not prelude(S,T,t).

% every thaw-class beat (motive.lp's list) steps the pair down for
% this window's purposes, plus the ceasefire and the stand-down.
% Negotiate joined the list first — the optimizer threaded a demand
% three beats after a deescalate with the unlisted normalize in
% between — and the tie-builders (forge_ties, provide_aid,
% form_alliance) joined the same way: trading partners at 4,
% demands at 6, the forge_ties beat unlisted and the window shut.
% A dispute settled and re-soured within two beats is the same
% wiggle whatever settled it
deescalationBeat(S,T,t) :- dyad(N,S,T,t), thawClass(N).
deescalationBeat(S,T,t) :- event2("ceasefire",S,T,t).
deescalationBeat(S,T,t) :- event2("demobilize",S,T,t).
% capitulation is a de-escalation too: the fold that ends a campaign.
% Without these, a role's obligatory clash scheduled itself AFTER the
% surrender (counter-sanctions two beats past the white flag, lvl 2 --
% under truce_broken's floor, invisible to flip_flop): the capitulator's
% prompt re-escalation now pays, and the ordinariness tiebreak moves
% the clash to where the sane arc puts it -- resist first, then fold
deescalationBeat(S,T,t) :- event2("surrender",S,T,t).
deescalationBeat(S,T,t) :- event2("concede_demand",S,T,t).
deescalationBeat(S,T,t) :- event3("yield_to_pressure",S,T,P,t).
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(S,T,TT), TT >= t-2, TT < t.
% ...and DIRECTION-BLIND, like bad_faith: the counterpart's prompt
% re-escalation after receiving the olive branch is the same wiggle
% (relief at 4, threats at 5 -- the beneficiary re-souring buys the
% same breadth the mover's own reversal would)
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, deescalationBeat(T,S,TT), TT >= t-2, TT < t.

% a mediation settles the MEDIATED pair -- for this window only. A
% brokered pair re-escalating within two beats of the reopened
% channel is the same wiggle (channels reopened; forces massed the
% next week), and it was the cheapest unpriced move left once the
% settle classes joined the list above. Deliberately NOT a
% deescalationBeat: a mediation answers nothing (dangling stays the
% pair's own business -- a rarity-1 broker beat must not launder an
% unanswered provocation)
brokeredPair(S,T,t) :- event3("mediate",M,S,T,t).
brokeredPair(S,T,t) :- event3("mediate_conflict",M,S,T,t).
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(S,T,TT), TT >= t-2, TT < t.
implausibility(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 2, brokeredPair(T,S,TT), TT >= t-2, TT < t.

% the CLASS-BLIND wiggle: the ladder itself stepped down and back up
% on the same dyad within three beats — settle-then-re-sour reads as
% bad faith whatever action names did it. The rules above key on
% ladder levels of the ACTING class, so level-0 relation movers
% (condemnations, a concession's own restoration) slipped through:
% the optimizer settled a dyad precisely to re-sour it cheaply for
% breadth. Loud re-escalations (level 2+ acts) are exempt here —
% flip_flop and truce_broken already price those; this rule prices
% only the quiet ones they cannot see
loudBeat(S,T,t) :- dyad(N,S,T,t), escalationLevel(N,L), L >= 2.
loudBeat(S,T,t) :- dyad(N,T,S,t), escalationLevel(N,L), L >= 2.
implausibility(dynam, bad_faith(S,T), t, 5) :-
    upshift(S,T,t), downshift(S,T,TT), TT >= t-3, TT < t, S < T,
    not loudBeat(S,T,t).

ceasefireBetween(S,T,t) :- event2("ceasefire",S,T,t).
ceasefireBetween(S,T,t) :- event2("ceasefire",T,S,t).
implausibility(dynam, truce_broken(S,T), t, 6) :-
    dyad(N,S,T,t), escalationLevel(N,L), L >= 3, ceasefireBetween(S,T,TT), TT >= t-3, TT < t.

repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(dynam, stutter(N), t, 2) :-
    repeatedAction(t), eventName(N,t),
    N != "recover", N != "sustain_ally", N != "offensive".

% retelling: the same event class on the same principals anywhere in
% the telling reads staged — repetition also trivially self-grounds
% the causal chain, so it must not be cheap. Genuinely sustainable
% beats are exempt.
sustained("recover"). sustained("sustain_ally"). sustained("offensive").
implausibility(dynam, retold(N,A), t, 4) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustained(N).
implausibility(dynam, retold(N,A,B), t, 4) :-
    event2(N,A,B,t), event2(N,A,B,TT), TT < t, not sustained(N).
implausibility(dynam, retold(N,A,B), t, 4) :-
    event3(N,A,B,_,t), event3(N,A,B,_,TT), TT < t, not sustained(N).
implausibility(dynam, retold(N,A,B), t, 4) :-
    event4(N,A,B,_,_,t), event4(N,A,B,_,_,TT), TT < t, not sustained(N).

% ...and DIRECTION-BLIND for the symmetric classes: "A and B talk"
% is the same beat whichever way told, and the optimizer had learned
% to re-run settle and mediation classes with the args swapped --
% two normalizations in one telling, retold-free. Only classes whose
% telling is symmetric qualify: reciprocal DIRECTIONAL moves
% (a deescalate answered by a deescalate, aid answered in kind) are
% the GRIT pattern motive rewards, not a rerun
symClass("negotiate"). symClass("consult"). symClass("summit").
symClass("ceasefire"). symClass("forge_ties"). symClass("form_alliance").
implausibility(dynam, retold(N,A,B), t, 4) :-
    event2(N,A,B,t), event2(N,B,A,TT), TT < t, symClass(N).
implausibility(dynam, retold(N,A,B), t, 4) :-
    event3(N,A,B,_,t), event3(N,B,A,_,TT), TT < t, symClass(N).
% the mediation pair swaps the same way under the same broker
symBroker("mediate"). symBroker("mediate_conflict").
implausibility(dynam, retold(N,M,S,T), t, 4) :-
    event3(N,M,S,T,t), event3(N,M,T,S,TT), TT < t, symBroker(N).

conflictStarted(S,T,t) :- holds2("in_conflict",S,T,t), not holds2("in_conflict",S,T,t-1).
implausibility(dynam, blitz_peace(S,T), t, 3) :-
    ceasefireBetween(S,T,t), conflictStarted(S,T,TT), TT >= t-1, TT < t.

% a coercive move is answered once the target moves on the pair in a
% later beat (counter, concession — any dyad beat back), or once the
% pair stands down; the check program charges what still dangles.
% The mover's OWN stand-down answers only its sub-war coercion: a
% wound-down campaign of threats is a story, but an opened war the
% target never acknowledged cannot be laundered by the aggressor
% demobilizing — war-level moves dangle until the target responds or
% a ceasefire actually ends the war
answered(S,T,TT) :- dyad(_,T,S,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(S,T,t),  dyad(N,S,T,TT), TT < t,
                    escalationLevel(N,L), L < 4.
answered(S,T,TT) :- event2("ceasefire",S,T,t), dyad(_,S,T,TT), TT < t.
answered(S,T,TT) :- deescalationBeat(T,S,t),  dyad(_,S,T,TT), TT < t.

%% ========================================================================
#program check(t).

% dynam: escalation that dangles — a coercive move the target never
% answers within the telling reads staged. The last two beats get a
% REDUCED rate, not a free pass: their answer may fall past the
% horizon, but the optimizer had learned to park its provocations
% there
implausibility(dynam, dangling(N,S,T), TT, 5) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), TT <= t-2.
implausibility(dynam, dangling(N,S,T), TT, 2) :-
    query(t), dyad(N,S,T,TT), escalationLevel(N,L), L >= 2,
    not answered(S,T,TT), TT > t-2.

% the loaded gun: the pair made its peace on stage (pairCalm,
% motive.lp), yet forces massed BEFORE the settlement still stand
% trained at the close — the posture the peace stepped over. As a
% LICENSE it is dead (liveMark: gunpoint, pressed, and prelude all
% stopped reading stepped-over marks), but the posture itself is
% deliberately read RAW here — Korea is real, so it is priced, not
% banned — and the pull is toward a demobilize beat, which reads the
% standing mark, chains, and clears the charge. Forces massed AFTER
% the settlement are a cliffhanger, not a stepped-over gun: dangling
% and flip_flop own those
implausibility(dynam, loaded_gun(A,B), t, 3) :-
    query(t), pairCalm(A,B,TS), holds2("mobilized",A,B,TS),
    holds2("mobilized",A,B,t).

% dynam: the record's ladder churns but barely drifts — thaw and
% souring balance in the archive (driftRate: |down - up| over all
% counted pair-week transitions). A story may drift, net, only about
% as far as the archive does; monotone reconciliation and monotone
% collapse both pay per excess step.
#defined driftRate/2.
pairCount(P) :- query(t), P = #count{ S,T : country(S), country(T), S != T }.
downshiftCount(D) :- query(t), D = #count{ S,T,TT : downshift(S,T,TT) }.
upshiftCount(U)   :- query(t), U = #count{ S,T,TT : upshift(S,T,TT) }.
implausibility(dynam, drift_glut, t, (N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, N > A.

% the see-saw itself, spacing-immune: net drift is blind to
% oscillation (a wiggle's shifts cancel) and every window above can
% be outspaced at a long enough horizon — so the pair's shift
% SEQUENCE is judged whole. One direction reversal is a story arc
% (resist then fold, probe then settle); every further reversal on
% the same pair pays wherever it lands
shiftAt(S,T,TT,up)   :- query(t), upshift(S,T,TT),   S < T.
shiftAt(S,T,TT,down) :- query(t), downshift(S,T,TT), S < T.
shiftBetween(S,T,T1,T2) :- shiftAt(S,T,T1,_), shiftAt(S,T,T2,_),
                           shiftAt(S,T,TM,_), T1 < TM, TM < T2.
reversal(S,T,T2) :- shiftAt(S,T,T1,D1), shiftAt(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(dynam, see_saw(S,T), TT, 4) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.

:- query(t), #sum{ W,R,TT : implausibility(dynam,R,TT,W)    } > b_dynam.
