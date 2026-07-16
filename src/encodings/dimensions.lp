%% dimensions: the behaviour signature of a future.
%%
%% Two futures are meaningfully different when they differ in what an
%% analyst would put in the scenario's one-line summary — not in the
%% ordering or dressing of the beats that got there. This file projects
%% every model onto that summary, the behaviour-space dimensions:
%%
%%   sigLevel(A, B, L)      where each dyad's security ladder ends
%%   sigWar                 a new war was entered somewhere in the story
%%   sigDomestic(C, O)      how each domestic strand ends (reformed /
%%                          repressed / protesting)
%%   sigMobilized(C)        who ends on a war footing
%%   sigEconTrend(C, T)     each economy's direction over the story
%%                          (up / down / flat)
%%   sigEnd(E)              settled (story reached a resting point) or
%%                          open (still in motion at the window's edge)
%%
%% The sig* atoms are #shown, so a driver can group models into
%% behaviour classes and keep the best-scoring witness per class; they
%% are also #projected, so running clingo with --project enumerates one
%% model PER CLASS directly (Dator's archetypes as answer sets).
%%
%% Requires scenario-core.lp and soundness.lp (acted, eventName) and
%% the driver's actionBase/2 facts.

#program base.

ladderLevel("neutral"). ladderLevel("tense").
ladderLevel("hostile"). ladderLevel("in_conflict").

warEntryBase("attack"). warEntryBase("strike"). warEntryBase("join_war").

#show sigLevel/3.     #project sigLevel/3.
#show sigWar/0.       #project sigWar/0.
#show sigDomestic/2.  #project sigDomestic/2.
#show sigMobilized/1. #project sigMobilized/1.
#show sigEconTrend/2. #project sigEconTrend/2.
#show sigEnd/1.       #project sigEnd/1.

#program step(t).

warEnteredBy(t) :- eventName(t, N), actionBase(N, B), warEntryBase(B).
warEnteredBy(t) :- warEnteredBy(t-1).

#program check(t).

sigLevel(A, B, L) :- query(t), ladderLevel(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).

sigWar :- query(t), warEnteredBy(t).

sigDomestic(C, reformed) :- query(t),
    holds(variable(("reformed", C)), value(variable(("reformed", C)), true), t).
sigDomestic(C, repressed) :- query(t),
    holds(variable(("repressed", P, C)), value(variable(("repressed", P, C)), true), t).
sigDomestic(C, protesting) :- query(t),
    holds(variable(("protesting", P, C)), value(variable(("protesting", P, C)), true), t).

sigMobilized(C) :- query(t),
    holds(variable(("mobilized", C)), value(variable(("mobilized", C)), true), t).

sigEconTrend(C, up) :- query(t),
    numval(variable(("economy", C)), X, t), numval(variable(("economy", C)), X0, 0), X > X0.
sigEconTrend(C, down) :- query(t),
    numval(variable(("economy", C)), X, t), numval(variable(("economy", C)), X0, 0), X < X0.

sigEnd(settled) :- query(t), stopped(t).
sigEnd(open)    :- query(t), acted(t).
