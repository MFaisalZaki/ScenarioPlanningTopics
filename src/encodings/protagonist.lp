%% protagonist.lp -- the protagonist: whose story is this?
%%
%% The driver names a protagonist (focalCountry/1, from --focal) and
%% the TOP objective tier (@4) maximizes the breadth of its window:
%% the number of distinct counterparts whose standing with the
%% protagonist
%% ends the story net-changed (relationShifted, any standing
%% relation, either direction). Without a focalCountry fact this
%% file is inert.
%%
%% Objective-only by design: no constraint ties beats to the
%% protagonist.
%% The realism families still govern what may be told -- the
%% protagonist shapes the telling, it does not censor the world.
%%
%% Solver ELECTION of the protagonist
%% (1 { protagonist(C) : country(C) } 1) was
%% tried and parked: breadth elects the most MOVABLE country, not
%% the one the week's news is about.
%%
%% Priorities: protagonist breadth @4 > antagonist spine @3 >
%% stakes and
%% cast @2 > world breadth @1 > ordinariness @0.

#program base.

#defined focalCountry/1.

protagonist(C) :- focalCountry(C).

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
