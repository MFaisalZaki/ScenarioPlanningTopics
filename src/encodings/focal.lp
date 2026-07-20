%% focal.lp -- the protagonist question: whose window is this?
%%
%% The objectives already produce an implicit protagonist -- the
%% stake and cast tiers pull the telling toward whoever the window
%% can move -- but nothing names one, and a story can drift into an
%% ensemble of fragments. This file asks the v1 focal question in
%% v4's idiom: the solver ELECTS exactly one focal country, and the
%% top of the objective stack maximizes the BREADTH of its window --
%% the number of distinct counterparts its standing has net-moved
%% with by the close (shifted/3: the ladder, ties, sanctions,
%% postures, claims -- any standing relation, either direction).
%% Since the objectives range over the election too, the elected
%% country is the one whose standing this window can move the most:
%% the story of the week, with its protagonist named.
%%
%% Deliberately objective-only: no gate ties beats to the focal (the
%% families keep governing what may be told; loose_thread already
%% bounds side plots), so a beat that serves no focal breadth can
%% still be told when the lower tiers want it -- the protagonist
%% shapes the telling, it does not censor the world. Priorities:
%% focal breadth @4, the antagonist's spine @3 (antagonist.lp),
%% stakes and cast @2, world breadth @1.
%%
%% INPUT-DRIVEN, for now: the protagonist is the driver's
%% focalCountry/1 fact (the driver's `focal` arg), and the file is
%% inert without one. Election -- the solver picking the country
%% whose standing the window can move the most -- is one choice rule
%% away (`1 { focal(C) : country(C) } 1.`) and deliberately parked:
%% breadth-of-movement elects the most MOVABLE country, not the one
%% the week's news is about, and that verdict wants its own
%% weighting before it runs free. The focal goes back out as
%% focalCountry in the task's dash spelling (@pddl) -- the driver's
%% v1-era reader and the renderer's "the week belongs to" line pick
%% it up unchanged.

#program base.

#defined focalCountry/1.

focal(C) :- focalCountry(C).

% a focal naming a non-country admits no story at all, rather than
% silently asking no question
:- focalCountry(C), not country(C).

#show focalCountry(@pddl(C)) : focal(C).

#program check(t).

% a counterpart the window moved: the focal's standing with B reads
% net-different at the close, in any standing relation, either
% direction
focalMoved(B) :- query(t), focal(F), shifted(R,F,B), country(B), B != F.
focalMoved(B) :- query(t), focal(F), shifted(R,B,F), country(B), B != F.

% the protagonist question outranks the stack: the widest focal
% window wins; the antagonist's spine (@3, antagonist.lp), then
% stakes and cast, pick among the widest tellings
#maximize { 1@4,B : focalMoved(B) }.

% ...and the report: which counterparts moved (pure diagnosis,
% nothing joins on it)
#show focalMoved/1.
