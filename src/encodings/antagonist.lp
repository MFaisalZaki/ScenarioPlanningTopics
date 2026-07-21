%% antagonist.lp -- the opposing force.
%%
%% Antagonists come from the driver (antagonistCountry/1, from
%% --antagonist; several allowed). Each named antagonist must be a
%% cast country, distinct from the protagonist, and a protagonist
%% must exist --
%% otherwise no story is admitted. (Free solver election of the role
%% was tried and deleted: it cast token contests. It returns
%% RECORD-GATED: with no analyst-named opposition, only countries
%% whose dyad with the protagonist reads CONTESTED in the week's
%% reporting -- momentum's volume floor, with at least a third of
%% the pooled coverage conflictual -- may stand, and the objectives
%% cast one or more of them. The ticket, buy-off, and exchange
%% disciplines below apply to elected and named antagonists alike,
%% which is what keeps an elected contest from being token.)
%%
%% Two demands on EACH holder of the role:
%%   * hard constraint: at least one serious coercive beat (ladder
%%     level 2+) against the protagonist -- an opposing force that
%%     never
%%     opposes is a bystander, not a role. A clash the protagonist
%%     concedes to within two beats does not count: a demand
%%     manufactured to be conceded to is scripted opposition
%%   * objective (@3): prefer stories where the protagonist-
%%     antagonist
%%     dyad carries beats in BOTH directions -- clash and response,
%%     not monologue (answeredSpine); and each antagonist so engaged
%%     bids once (worth several exchanges), so a second contested
%%     front outbids one front dug deeper -- when the story can
%%     honestly answer it, never by decree
%%
%% Everything else stays the families' business: dangling prices a
%% clash the protagonist never answers, motive still gates thaws
%% on the
%% spine, and the budgets cap the total.

#program base.

#defined antagonistCountry/1.
#defined escalationLevel/2.

antagonist(C) :- antagonistCountry(C).

% ELECTION, record-gated: with no analyst-named opposition, the
% week's reporting nominates -- a candidate's dyad with the
% protagonist must be CONTESTED (momentum's volume floor, at least
% a third of the pooled coverage conflictual; the inversion of
% motive.lp's two-thirds-cooperative momentum) -- and the
% objectives cast one or more nominees. A week with no contested
% dyad elects nobody and asks no antagonist question
contested(A,B) :- observedCoop(A,B,C1), observedCoop(B,A,C2),
                  observedTotal(A,B,T1), observedTotal(B,A,T2),
                  T1 + T2 >= 40, 3*(C1 + C2) < 2*(T1 + T2).
namedAntagonist :- antagonistCountry(_).
antagonistNominee(A) :- protagonist(F), contested(A,F), country(A),
                        A != F.
someNominee :- antagonistNominee(_).
1 { electedAntagonist(A) : antagonistNominee(A) } :- not namedAntagonist,
                                                     someNominee.
antagonist(C) :- electedAntagonist(C).

% the role is relational: of the cast, opposing a named
% protagonist, and never the protagonist itself
:- antagonistCountry(C), not country(C).
:- antagonistCountry(_), not protagonist(_).
:- antagonistCountry(C), protagonist(C).

#show antagonistCountry(@pddl(C)) : antagonist(C).

#program step(t).

% the spine: any told beat on the protagonist-antagonist dyad,
% either
% direction (dyad/4 is actor-first, generate.lp)
spineBeat(t) :- dyad(_,F,A,t), protagonist(F), antagonist(A).
spineBeat(t) :- dyad(_,A,F,t), protagonist(F), antagonist(A).

% ...and the clash: an antagonist moves seriously against the
% protagonist (coher's campaign threshold: ladder level 2+)
antagonistClash(A,t) :- dyad(N,A,F,t), antagonist(A), protagonist(F), escalationLevel(N,L), L >= 2.

#program check(t).

% EVERY named antagonist must oppose: a bystander is not a role,
% and with several antagonists the demand is per-country — an
% encircling cast cannot ride on one member's aggression. A clash
% the protagonist buys off within two beats punches no ticket: a
% demand that exists only to be conceded to is scripted opposition,
% not an opposing force (the fold is still legal, still scores the
% exchange — it just cannot be the role's sole credential)
boughtOff(A,TT) :- antagonistClash(A,TT), event2("concede_demand",F,A,T2),
                   protagonist(F), T2 > TT, T2 <= TT+2.
hasClash(A) :- antagonistClash(A,TT), not boughtOff(A,TT).
:- query(t), antagonist(A), not hasClash(A).

% the dynamics: an EXCHANGE, not a monologue — a spine beat scores
% only when the dyad also carries a beat the other way, so an
% unanswered provocation earns the role nothing and the solver is
% pulled toward clash-and-response pairs (a closing cliffhanger
% stays legal — dangling merely prices it — it just stops being the
% objective's favorite shape). Below the protagonist question, above
% the stakes
spineBeatFrom(A,B,T) :- dyad(_,A,B,T), protagonist(A), antagonist(B).
spineBeatFrom(A,B,T) :- dyad(_,A,B,T), antagonist(A), protagonist(B).
answeredSpine(T) :- spineBeatFrom(A,B,T), spineBeatFrom(B,A,T2).
#maximize { 1@3,T : answeredSpine(T) }.

% ...and the contest is widest when EVERY holder of the role is
% engaged: an antagonist whose dyad with the protagonist carries
% beats BOTH ways bids once at the spine tier, worth several
% exchanges. The solver is thereby pulled to elect (and to weave) a
% second antagonist whenever the record nominates one and the story
% can genuinely answer it -- and never to parade one it cannot
% engage: the bid is earned by the answer, not the election, so an
% unengageable nominee is simply not cast. Named antagonists feel
% the same pull: the bid rewards answering each of them, which is
% what kept reading as the thin second front
engagedAntagonist(A) :- antagonist(A), protagonist(F),
                        spineBeatFrom(F,A,_), spineBeatFrom(A,F,_).
#maximize { 4@3,A : engagedAntagonist(A) }.

% ...shown, so the report can point at the contest and its unanswered
% remainder
#show spineBeat/1.
#show answeredSpine/1.
