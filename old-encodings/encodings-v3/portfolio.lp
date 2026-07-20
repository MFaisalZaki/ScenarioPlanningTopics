%% portfolio.lp -- stage-2 set selection over pooled trajectories.
%% Inputs (added by control.lp): member/1, pdesc/3.
%% Config (axes.lp): portfolio_size/1, pole/4, distinct_on/1, predet/2.
%% Semantics: Schwartz-style axis spanning; `relax` external switches to
%% diagnostic mode (maximize coverage, expose uncovered poles for targeted
%% top-up generation).

#defined member/1. #defined pdesc/3.    #defined pole/4.
#defined distinct_on/1. #defined predet/2.

#external relax.

{ select(I) : member(I) }.
:- portfolio_size(K), not relax, #count{ I : select(I) } != K.
:- portfolio_size(K), #count{ I : select(I) } > K.

poleap(A,P)    :- pole(A,P,D,S).
covered(A,P)   :- select(I), pole(A,P,D,S), pdesc(I,D,S).
uncovered(A,P) :- poleap(A,P), not covered(A,P).
:- uncovered(A,P), not relax.

% predetermined elements, re-checked at set level (belt and braces)
:- select(I), predet(D,S), not pdesc(I,D,S).

% forced all-different descriptor across the set (e.g. plot archetypes)
:- distinct_on(D), select(I), select(J), I < J, pdesc(I,D,S), pdesc(J,D,S).

% objective: axis coverage
#maximize{ 1@3, A,P : covered(A,P) }.

#show select/1.
#show uncovered/2.
