%% dynam.lp -- the escalation-shape family: ladders, not leaps.
%%
%% Escalation climbs one rung at a time (a war move needs conflict,
%% a prelude, or standing pressure); de-escalation does not whiplash
%% back within two beats; ceasefires are not broken within three or
%% signed the week the war began; the same beat does not stutter or
%% get retold; a coercive move the target never answers dangles (the
%% last two beats at a reduced rate -- their answer may fall past
%% the horizon, but the optimizer had learned to park provocations
%% there); and the story's net ladder drift stays within what the
%% archive's own churn admits (driftRate/2): thaw and souring
%% balance in the record, so monotone reconciliation and monotone
%% collapse both pay per excess step.

#const b_dynam    = 8.


#defined lvlf/2.

%% ========================================================================
#program base.

% the relation ladder's rungs, for drift tracking
lrank("neutral",0). lrank("tense",1). lrank("hostile",2). lrank("in_conflict",3).

%% ========================================================================
#program step(t).

% ladder motion, for the net-drift gate (levelAt at 0 comes from the
% same h2 projection of the init)
levelAt(S,T,L,t) :- h2(L,S,T,t), lrank(L,_).
levelAt(S,T,L,0) :- h2(L,S,T,0), lrank(L,_).
downshift(S,T,t) :- levelAt(S,T,L1,t-1), levelAt(S,T,L2,t),
                    lrank(L1,R1), lrank(L2,R2), R2 < R1.
upshift(S,T,t)   :- levelAt(S,T,L1,t-1), levelAt(S,T,L2,t),
                    lrank(L1,R1), lrank(L2,R2), R2 > R1.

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
% capitulation is a de-escalation too: the fold that ends a campaign.
% Without these, a role's obligatory clash scheduled itself AFTER the
% surrender (counter-sanctions two beats past the white flag, lvl 2 --
% under truce_broken's floor, invisible to flip_flop): the capitulator's
% prompt re-escalation now pays, and the ordinariness tiebreak moves
% the clash to where the sane arc puts it -- resist first, then fold
deesc(S,T,t) :- occ2("surrender",S,T,t).
deesc(S,T,t) :- occ2("concede_demand",S,T,t).
deesc(S,T,t) :- occ3("yield_to_pressure",S,T,P,t).
implaus(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, deesc(S,T,TT), TT >= t-2, TT < t.
% ...and DIRECTION-BLIND, like bad_faith: the counterpart's prompt
% re-escalation after receiving the olive branch is the same wiggle
% (relief at 4, threats at 5 -- the beneficiary re-souring buys the
% same breadth the mover's own reversal would)
implaus(dynam, flip_flop(S,T), t, 4) :-
    dyad(N,S,T,t), lvlf(N,L), L >= 2, deesc(T,S,TT), TT >= t-2, TT < t.

% the CLASS-BLIND wiggle: the ladder itself stepped down and back up
% on the same dyad within three beats — settle-then-re-sour reads as
% bad faith whatever action names did it. The rules above key on
% ladder levels of the ACTING class, so level-0 relation movers
% (condemnations, a concession's own restoration) slipped through:
% the optimizer settled a dyad precisely to re-sour it cheaply for
% breadth. Loud re-escalations (level 2+ acts) are exempt here —
% flip_flop and truce_broken already price those; this rule prices
% only the quiet ones they cannot see
loud(S,T,t) :- dyad(N,S,T,t), lvlf(N,L), L >= 2.
loud(S,T,t) :- dyad(N,T,S,t), lvlf(N,L), L >= 2.
implaus(dynam, bad_faith(S,T), t, 5) :-
    upshift(S,T,t), downshift(S,T,TT), TT >= t-3, TT < t, S < T,
    not loud(S,T,t).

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

%% ========================================================================
#program check(t).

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

:- query(t), #sum{ W,R,TT : implaus(dynam,R,TT,W)    } > b_dynam.
