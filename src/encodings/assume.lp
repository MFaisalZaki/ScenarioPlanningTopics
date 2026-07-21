%% assume.lp -- one stated premise the record cannot show. The
%% license stands while this file is loaded; rename it out of
%% encodings/ to withdraw it.
%%
%% Not a seventh family: a LICENSE. Motive is the one thing the news
%% feed cannot see, so the analyst may posit ONE unobservable premise
%% and let it drive beats like any recorded driver. The menu is
%% symmetric — two thaw licenses, two escalation licenses:
%%   quiet_understanding(S,T)  a back-channel accord on the pair:
%%                             licenses that dyad's thaws, both ways
%%   domestic_turn(S)          a government's unannounced pivot to
%%                             calm abroad: licenses all of S's thaws
%%   hidden_grievance(S,T)     an unstated quarrel S nurses against
%%                             T: waives coher's groundless_campaign
%%                             on that direction — the campaign has
%%                             a stake the record cannot see
%%   domestic_hardening(S)     the pivot's dark mirror, an
%%                             unannounced turn toward confrontation
%%                             abroad: waives groundless_campaign
%%                             for all of S's campaigns
%%
%% No budget; four disciplines instead (from abductive logic
%% programming and default logic):
%%   necessity  enforced by the objective ladder itself: posits are
%%              minimized at @0, below the story tiers and ABOVE the
%%              ordinariness tiebreak (@-1, generate.lp). One solve
%%              searches premised and premise-free stories together,
%%              and the optimizer settles the story tiers first, so
%%              a premise survives only where no premise-free story
%%              matches them: a premise may buy story, never polish.
%%   rebuttal   the story itself must not contradict the premise
%%              (the assumed dove does not swing). The record never
%%              rebuts -- a back channel amid open war is Oslo.
%%   coverage   the premise must directly license 2+ beats; one
%%              beat's excuse is ad hoc. Counted at the source, not
%%              net of the record, so an arc-organizing premise can
%%              pass even though thread carries its later beats.
%%   parsimony  the same @0 minimize read from the other side:
%%              among premised optima, fewest premises — a posit
%%              that buys nothing is never stated.
%%
%% One premise per scenario: a story that needs two counterfactuals
%% is two stories. The premise rides the drivenBy ledger and the
%% report confesses it up front.

#program base.

% the menu, and the one-premise cap
candidatePremise(quiet_understanding(S,T)) :- country(S), country(T), S < T.
candidatePremise(domestic_turn(S))         :- country(S).
candidatePremise(hidden_grievance(S,T))    :- country(S), country(T), S != T.
candidatePremise(domestic_hardening(S))    :- country(S).
0 { posit(A) : candidatePremise(A) } 1.

% the escalation premises' teeth: the assumed stake waives coher's
% groundless_campaign charge on the licensed direction (coher.lp
% reads premiseCampaign/2). Bolts stay bolts: a hidden quarrel
% explains a campaign's persistence, not a stranger picked from
% nowhere
premiseCampaign(S,T) :- posit(hidden_grievance(S,T)).
premiseCampaign(S,T) :- posit(domestic_hardening(S)), country(T), S != T.

% parsimony doubling as the necessity gate: above the ordinariness
% tiebreak, below the story tiers — an idle premise is never stated,
% and a premise-free story that matches the story tiers always wins
#minimize { 1@0,A : posit(A) }.

#show assumption(A) : posit(A).

%% ========================================================================
#program step(t).

% a posited premise is a driver like any other -- ledger included
% (the pair's premise licenses both directions; the turn, its mover)
premiseDriver(S,T,quiet_understanding(S,T),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(S,T)).
premiseDriver(S,T,quiet_understanding(T,S),t) :- thawBeat(S,T,t),
                                        posit(quiet_understanding(T,S)).
premiseDriver(S,T,domestic_turn(S),t)         :- thawBeat(S,T,t),
                                        posit(domestic_turn(S)).
% ...and the escalation licenses ride the same ledger: the premised
% quarrel is the campaign's spoken reason
premiseDriver(S,T,hidden_grievance(S,T),t)    :- escBeat(S,T,t),
                                        posit(hidden_grievance(S,T)).
premiseDriver(S,T,domestic_hardening(S),t)    :- escBeat(S,T,t),
                                        posit(domestic_hardening(S)).
driven(S,T,t) :- premiseDriver(S,T,_,t), thawBeat(S,T,t).
drivenBy(t,A) :- premiseDriver(_,_,A,t).

% Reiter's justification: the telling must not rebut its own premise
% (the assumed dove does not swing, the assumed griever does not
% warm, the assumed hawk does not thaw)
:- posit(domestic_turn(S)), escBeat(S,_,t).
:- posit(quiet_understanding(S,T)), escBeat(S,T,t).
:- posit(quiet_understanding(S,T)), escBeat(T,S,t).
:- posit(hidden_grievance(S,T)), thawBeat(S,T,t).
:- posit(domestic_hardening(S)), thawBeat(S,_,t).

% coverage bookkeeping: the beats the premise directly licenses
% (gross, not net of the record -- see the header on thread)
carried(A,t) :- premiseDriver(_,_,A,t).

%% ========================================================================
#program check(t).

% the ad-hocness bar: the premise shows in the telling twice or more,
% or is not stated at all
:- query(t), posit(A), #count{ TT : carried(A,TT) } < 2.
