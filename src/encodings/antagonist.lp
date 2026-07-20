%% antagonist.lp -- the opposing force: a contest, not a courtesy.
%%
%% A protagonist alone names whose window it is (focal.lp); DRAMA
%% needs an opposing force. Antagonists are the driver's
%% antagonistCountry/1 facts -- input-driven, like the focal, one
%% fact per antagonist: several countries may hold the role at once
%% (the encircled-protagonist story), and every rule below is
%% set-based, so plurality costs nothing. The role is relational:
%% an antagonist without a focal, equal to it, or outside the cast
%% admits no story at all. (Solver election of the role was built
%% and deleted: it cast token contests and padded the cast to pay
%% for them -- the analyst names the opposition.) What the role
%% asks, of EACH holder:
%%   THE CONTEST IS TOLD   at least one serious coercive beat
%%                         (ladder level 2+) by the antagonist
%%                         against the focal -- the one hard demand;
%%                         an opposing force that never opposes is a
%%                         bystander, not a role
%%   THE SPINE IS ACTIVE   among admissible stories, prefer the ones
%%                         where the focal-antagonist dyad carries
%%                         more of the telling -- clashes, answers,
%%                         settlements: all spine beats count, a
%%                         duel includes its truce
%% Everything else stays the families' business: dangling already
%% prices a clash the focal never answers, the motive family still
%% demands a driver for any thaw on the spine, and the budgets keep
%% the contest inside the record's envelope. Priorities: focal
%% breadth @4 (focal.lp), the active spine @3, stakes and cast @2,
%% world breadth @1. More roles (a patron behind the antagonist, a
%% torn ally) would follow the same pattern: an input fact, a
%% relational check, one structural demand, one tier.

#program base.

#defined antagonistCountry/1.
#defined lvlf/2.

antag(C) :- antagonistCountry(C).

% the role is relational: of the cast, opposing a named focal, and
% never the focal itself
:- antagonistCountry(C), not country(C).
:- antagonistCountry(_), not focal(_).
:- antagonistCountry(C), focal(C).

#show antagonistCountry(@pddl(C)) : antag(C).

#program step(t).

% the spine: any told beat on the focal-antagonist dyad, either
% direction (dyad/4 is actor-first, generate.lp)
spineBeat(t) :- dyad(_,F,A,t), focal(F), antag(A).
spineBeat(t) :- dyad(_,A,F,t), focal(F), antag(A).

% ...and the clash: an antagonist moves seriously against the
% focal (coher's campaign threshold: ladder level 2+)
antagClash(A,t) :- dyad(N,A,F,t), antag(A), focal(F), lvlf(N,L), L >= 2.

#program check(t).

% EVERY named antagonist must oppose: a bystander is not a role,
% and with several antagonists the demand is per-country — an
% encircling cast cannot ride on one member's aggression
hasClash(A) :- antagClash(A,_).
:- query(t), antag(A), not hasClash(A).

% the dynamics: an EXCHANGE, not a monologue — a spine beat scores
% only when the dyad also carries a beat the other way, so an
% unanswered provocation earns the role nothing and the solver is
% pulled toward clash-and-response pairs (a closing cliffhanger
% stays legal — dangling merely prices it — it just stops being the
% objective's favorite shape). Below the protagonist question, above
% the stakes
spineDir(A,B,T) :- dyad(_,A,B,T), focal(A), antag(B).
spineDir(A,B,T) :- dyad(_,A,B,T), antag(A), focal(B).
answeredSpine(T) :- spineDir(A,B,T), spineDir(B,A,T2).
#maximize { 1@3,T : answeredSpine(T) }.

% ...shown, so the report can point at the contest and its unanswered
% remainder
#show spineBeat/1.
#show answeredSpine/1.
