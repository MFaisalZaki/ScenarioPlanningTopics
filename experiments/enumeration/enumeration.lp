%% enumeration.lp -- the exhaustive-enumeration overlay.
%%
%% Loaded after geopolitics.lp as part of the experiment topic
%% (build.py). The run supplies NO event record and names no focal, so
%% the topic's record-gated elections degrade by their own rules: every
%% country carries newsWeight 0, every country is a focal nominee, and
%% the election chooses exactly one -- the solver picks the focal. The
%% antagonist and supporter elections find no nominees in an empty
%% record and stay silent, so no scenario owes an opposition ticket.
%%
%% This file adds only the experiment's contract and its two
%% differentiation axes; it derives no charge and no objective, and the
%% run ignores the objective stack anyway (--opt-mode=ignore): the
%% realism families GATE, nothing picks, and projective enumeration
%% (--project) returns one witness per distinct axis fingerprint.

%% ========================================================================
#program base.

% the experiment's contract, as a constraint rather than a trust: every
% scenario names exactly one focal country
hasFocal :- protagonist(_).
:- not hasFocal.
:- protagonist(C1), protagonist(C2), C1 < C2.

%% ========================================================================
#program check(t).

% the two axes scenarios are differentiated on, both read over the
% whole telling (TT = 1..t), both either direction of a symmetric
% fluent:
%
%   warWith(C)  -- C and the focal stood in open war at some point of
%                  the telling. No pair opens in_conflict on this
%                  board, so this is exactly "got into war during the
%                  scenario".
%   allyOf(C)   -- C BECAME the focal's ally: allied held at some
%                  point of the telling and did not hold on the
%                  opening board (a standing ally that merely stays
%                  is not news).
focal(C) :- protagonist(C).

warWith(C) :- query(t), protagonist(F), country(C), C != F, TT = 1..t,
              holds2("in_conflict", F, C, TT).
warWith(C) :- query(t), protagonist(F), country(C), C != F, TT = 1..t,
              holds2("in_conflict", C, F, TT).

allyOf(C) :- query(t), protagonist(F), country(C), C != F, TT = 1..t,
             holds2("allied", F, C, TT), not holds2("allied", F, C, 0).
allyOf(C) :- query(t), protagonist(F), country(C), C != F, TT = 1..t,
             holds2("allied", C, F, TT), not holds2("allied", C, F, 0).

% the projection: two scenarios are THE SAME for this experiment when
% they agree on who the focal is, who it warred with, and who newly
% allied with it -- `clingo --project` then enumerates one witness per
% distinct (focal, warWith, allyOf) class
#project focal/1.
#project warWith/1.
#project allyOf/1.

#show focal/1.
#show warWith/1.
#show allyOf/1.
