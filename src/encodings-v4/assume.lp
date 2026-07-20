%% assume.lp -- the analyst's stated premise (abduction, scoped to motive).
%%
%% Not a seventh family: a LICENSE. The motive family reads the record
%% and only the record -- but motive is the one thing the news feed
%% cannot see, and the closed world is weakest exactly there: a silent
%% record is not an absent reason. This file lets the solver do what
%% the scenario desk does: state ONE premise the evidence cannot
%% rebut, and let it drive what the record cannot.
%%
%% No budget. The discipline is borrowed whole from the literature,
%% three clauses deep:
%%   necessity  (abductive logic programming: Kakas-Kowalski-Toni;
%%              Poole's Theorist) -- the driver solves twice: once
%%              with this file dark (assumeMode false, the premise-
%%              free control), once lit. The premised story stands
%%              only if it strictly beats the control ABOVE the
%%              ordinariness tier: a premise may buy story, never
%%              polish. Farming is not priced out -- it is impossible.
%%   rebuttal   (Reiter's default logic) -- a premise the telling
%%              itself contradicts is no premise: the assumed dove
%%              does not swing, the quiet partners trade no blows.
%%              The RECORD never rebuts (a back channel amid open war
%%              is Oslo, not a contradiction); only the story can.
%%   coverage   (inference to the best explanation; the ad-hocness
%%              bar) -- the premise must SHOW in the telling: two or
%%              more beats it directly licenses. One beat's excuse is
%%              ad hoc. Deliberately counted at the SOURCE, not net of
%%              the record: a premise's first driven beat feeds thread,
%%              and thread then wears the record's coat on every beat
%%              downstream -- netting out "already-driven" beats would
%%              make the premise launder its own credit away and no
%%              arc-organizing premise could ever pass.
%%   parsimony  (ALP's minimal Delta) -- fewest premises, at the very
%%              bottom of the objective stack (@-1, beneath even the
%%              ordinariness tiebreak): a posit that buys nothing is
%%              never stated, and no story objective ever bends to
%%              avoid one.
%%
%% The menu is deliberately NOT the recorded taxonomy -- sanctions
%% either stand or they don't; assuming observables would contradict
%% the record, not complete it. What may be posited is the
%% unobservable:
%%   quiet_understanding(S,T)  a back-channel accord on the pair:
%%                             licenses that dyad's conciliatory
%%                             register, both directions
%%   domestic_turn(S)          a government's unannounced pivot toward
%%                             calm abroad: licenses all of S's thaws
%% One premise per scenario -- the scenario desk's own rule: a story
%% that needs two counterfactuals is two stories.
%%
%% A posited premise drives like a recorded one: it rides the
%% drivenBy ledger, satisfies no-thaw-from-nowhere, and -- the beat
%% then pricing nothing -- flows down thread like any driver. The
%% premise enters once and flows; the report confesses it up front.

#program base.

% the two-shot gate: the driver solves the control with this dark
#external assumeMode.

% the menu, and the one-premise cap
cand(quiet_understanding(S,T)) :- country(S), country(T), S < T.
cand(domestic_turn(S))         :- country(S).
0 { posit(A) : cand(A) } 1 :- assumeMode.

% parsimony, beneath everything: an idle premise is never stated
#minimize { 1@-1,A : posit(A) }.

#show assumption(A) : posit(A).

%% ========================================================================
#program step(t).

% a posited premise is a driver like any other -- ledger included
% (the pair's premise licenses both directions; the turn, its mover)
adrv(S,T,quiet_understanding(S,T),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(S,T)).
adrv(S,T,quiet_understanding(T,S),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(T,S)).
adrv(S,T,domestic_turn(S),t)         :- thawBeat(S,T,t),
                                        posit(domestic_turn(S)).
driven(S,T,t) :- adrv(S,T,_,t).
drivenBy(t,A) :- adrv(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise
:- posit(domestic_turn(S)), escBeat(S,_,t).
:- posit(quiet_understanding(S,T)), escBeat(S,T,t).
:- posit(quiet_understanding(S,T)), escBeat(T,S,t).

% coverage bookkeeping: the beats the premise directly licenses
% (gross, not net of the record -- see the header on thread)
carried(A,t) :- adrv(_,_,A,t).

%% ========================================================================
#program check(t).

% the ad-hocness bar: the premise shows in the telling twice or more,
% or is not stated at all
:- query(t), posit(A), #count{ TT : carried(A,TT) } < 2.
