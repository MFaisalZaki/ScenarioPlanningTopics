%% protagonist.lp -- the protagonist: whose story is this?
%%
%% The driver names a protagonist (focalCountry/1, from --focal) and
%% the TOP objective tier (@4) maximizes the breadth of its window:
%% the number of distinct counterparts whose standing with the
%% protagonist
%% ends the story net-changed (relationShifted, any standing
%% relation, either direction). Without a focalCountry fact the
%% record-gated election below crowns one instead: every story has
%% exactly one protagonist.
%%
%% Objective-only by design: no constraint ties beats to the
%% protagonist.
%% The realism families still govern what may be told -- the
%% protagonist shapes the telling, it does not censor the world.
%%
%% Solver ELECTION of the protagonist: free election
%% (1 { protagonist(C) : country(C) } 1) was tried and parked --
%% breadth elects the most MOVABLE country, not the one the week's
%% news is about. It returns here RECORD-GATED: with no analyst-named
%% focal, only countries carrying at least half the heaviest
%% country's reporting weight (observed/4, both directions) may
%% stand, and the objectives pick among those. Newsworthiness gates,
%% story quality elects; a named --focal still overrides.
%%
%% Priorities: protagonist breadth @4 > antagonist spine @3 >
%% stakes and
%% cast @2 > world breadth @1 > ordinariness @0.

#program base.

#defined focalCountry/1.
#defined observed/4.

protagonist(C) :- focalCountry(C).

% ELECTION, record-gated: with no analyst-named focal, the week's
% reporting weight nominates -- a candidate must carry at least half
% the heaviest country's coverage -- and the objectives pick ONE
% among the nominees. Eligibility is newsworthiness, never
% movability: the gate is data, only the choice is story
newsWeight(C,N) :- country(C),
    N = #sum{ K,B,R,out : observed(C,B,R,K) ;
              K,B,R,in  : observed(B,C,R,K) }.
topNewsWeight(M) :- M = #max{ N : newsWeight(_,N) }.
focalNominee(C) :- newsWeight(C,N), topNewsWeight(M), 2*N >= M.
namedFocal :- focalCountry(_).
someFocalNominee :- focalNominee(_).
% (a record-less task -- the toy worlds -- has no nominees: it asks
% no focal question, as before, rather than admitting no story)
1 { electedFocal(C) : focalNominee(C) } 1 :- not namedFocal,
                                             someFocalNominee.
protagonist(C) :- electedFocal(C).

% a protagonist naming a non-country admits no story at all,
% rather than
% silently asking no question
:- focalCountry(C), not country(C).

#show focalCountry(@pddl(C)) : protagonist(C).

#program check(t).

% a counterpart the window moved: the protagonist's standing with
% B reads
% net-different at the close, in any standing relation, either
% direction
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,F,B), country(B), B != F.
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,B,F), country(B), B != F.

% the protagonist question outranks the stack: the widest
% window wins; the antagonist's spine (@3, antagonist.lp), then
% stakes and cast, pick among the widest tellings
#maximize { 1@4,B : protagonistMoved(B) }.

% ...and the report: which counterparts moved (pure diagnosis,
% nothing joins on it)
#show protagonistMoved/1.
