%% supporter.lp -- the supporting cast: who stands beside the
%% protagonist?
%%
%% Supporters come from the driver (allyCountry/1, from --ally;
%% several allowed) or, with none named, from RECORD-GATED election:
%% a nominee's dyad with the protagonist must carry momentum
%% (motive.lp's two-thirds-cooperative test over the week's pooled
%% reporting -- the exact mirror of antagonist.lp's contested, and
%% mutually exclusive with it: no country can be nominated for both
%% sides of the same protagonist). The objectives cast zero or more:
%% no story is forced to have friends.
%%
%% One demand on EACH holder of the role (the ticket, mirroring the
%% antagonist's clash): at least one HELP beat -- patronage with the
%% protagonist as beneficiary, an alliance sealed with it, brokering
%% a dispute it is party to, or a serious move against one of its
%% antagonists. A patron who never helps is a bystander, not a role.
%% And LOYALTY (Reiter, like the premise rebuttals): a supporter
%% neither moves seriously against the protagonist nor patronizes
%% its antagonists -- the double game is legal only for countries
%% the report does not vouch for.
%%
%% And the bid (@3, the spine tier -- worth two exchanges, half a
%% second front): help that LANDS ON THE CONTEST -- funding or
%% joining the protagonist's fight against an antagonist, brokering
%% a spine dyad, pressuring its foe -- earns the supporter its bid. Generic warmth (an aid packet, a
%% partnership) punches a named supporter's ticket but earns
%% nothing, and an ELECTED supporter must be engaged with the
%% contest or it is not cast at all: the role is for mattering to
%% the story's war, never for standing near it.

#program base.

#defined allyCountry/1.
#defined escalationLevel/2.

supporter(C) :- allyCountry(C).

% the named role is relational, like the others
:- allyCountry(C), not country(C).
:- allyCountry(_), not protagonist(_).
:- allyCountry(C), protagonist(C).
:- supporter(C), antagonist(C).

% ELECTION, record-gated (the antagonist's mirror): momentum on the
% dyad with the protagonist nominates; the objectives cast any
% number, including none
namedAlly :- allyCountry(_).
supporterNominee(C) :- protagonist(F), momentum(C,F), country(C),
                       C != F, not antagonist(C).
{ electedSupporter(C) : supporterNominee(C) } :- not namedAlly.
supporter(C) :- electedSupporter(C).

#show supporterCountry(@pddl(C)) : supporter(C).

%% ========================================================================
#program step(t).

% the ticket: help, in any register (patronBeat/brokerBeat are
% motive.lp's projections; patronBeat(S,T,U) is patron, beneficiary,
% adversary)
helpBeat(C,t) :- patronBeat(C,F,U,t), protagonist(F).
helpBeat(C,t) :- event2("provide_aid",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",C,F,t), protagonist(F).
helpBeat(C,t) :- dyad("form_alliance",F,C,t), protagonist(F).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(S).
helpBeat(C,t) :- brokerBeat(C,S,T,t), protagonist(T).
helpBeat(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).

% ...and the spine-landing subset the bid reads: the help touches
% the protagonist's actual contest. supportiveDyad guards the
% pressure reading: arm_ally's ladder level prices its escalation
% toward the THIRD-PARTY adversary, but its acting dyad runs
% patron -> beneficiary — without the guard, ARMING the antagonist
% read as pressuring it (a supporter once earned its credential by
% arming the protagonist's enemy)
supportiveDyad("arm_ally").
spineHelp(C,t) :- patronBeat(C,F,U,t), protagonist(F), antagonist(U).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(S), antagonist(T).
spineHelp(C,t) :- brokerBeat(C,S,T,t), protagonist(T), antagonist(S).
spineHelp(C,t) :- dyad(N,C,A,t), escalationLevel(N,L), L >= 2,
                 antagonist(A), not supportiveDyad(N).

% Reiter once more: the cast friend does not turn its coat. A
% supporter neither moves seriously against the protagonist, nor
% arms, funds, backs or allies with its antagonists — patronage
% TOWARD the enemy is betrayal, not engagement (a stated role must
% not read both ways; the double game is legal for countries the
% report does not vouch for)
disloyal(C,t) :- dyad(N,C,F,t), escalationLevel(N,L), L >= 2,
                 protagonist(F), not supportiveDyad(N).
disloyal(C,t) :- patronBeat(C,A,U,t), antagonist(A).
disloyal(C,t) :- event2("provide_aid",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",C,A,t), antagonist(A).
disloyal(C,t) :- dyad("form_alliance",A,C,t), antagonist(A).
:- supporter(C), disloyal(C,t).

%% ========================================================================
#program check(t).

% every holder of the role helps at least once...
hasHelped(C) :- helpBeat(C,_).
:- query(t), supporter(C), not hasHelped(C).

% ...and an elected one must matter to the contest: with the bid
% earned by engagement and election otherwise free, an unengaged
% elected supporter would be a costless ornament on the report
engagedSupporter(C) :- supporter(C), spineHelp(C,_).
:- query(t), electedSupporter(C), not engagedSupporter(C).

% the bid: a supporter engaged with the contest bids at the SPINE
% tier -- above the stakes-and-cast tier, so election actually
% happens: worth two exchanges, half a second front (antagonist.lp's
% engagement bid), so the solver casts friends the war can use,
% prefers widening the contest to decorating it, and never casts
% friends for show
#maximize { 2@3,C : engagedSupporter(C) }.
