%% roles.lp -- the protagonist/antagonist role objectives.
%%
%% The story's shape as a contest: the protagonist question (depth @4),
%% the exchange objective (@3), and the opposition ticket every
%% antagonist must punch. Depends on chain.lp -- this is where the depth
%% the chain derives is paid for.
%%
%% Reads the interface (protagonist, antagonist, directed,
%% actionIntensity, dismissedClash), reification (involved) and chain
%% (depth). Depends on tuning.lp (serious_intensity). Reads roleClash/2
%% back from the topic's dismissedClash rule; drop this module and that
%% topic rule goes quiet (roleClash is #defined in interface.lp).

%% ========================================================================
#program step(t).

% the beats that bid: the protagonist stands anywhere in the beat
protagBeat(t) :- involved(F,t), protagonist(F).

% the spine: any told beat on the protagonist-antagonist pair, either
% direction; and the clash: an antagonist moves seriously against the
% protagonist
spineBeat(t) :- directed(_,F,A,t), protagonist(F), antagonist(A).
spineBeat(t) :- directed(_,A,F,t), protagonist(F), antagonist(A).
roleClash(A,t) :- directed(N,A,F,t), antagonist(A), protagonist(F),
                  actionIntensity(N,L), L >= serious_intensity.

%% ========================================================================
#program check(t).

% the protagonist question outranks the stack: the DEEPEST telling
% wins -- each protagonist beat bids once per rung of its chain, so
% depth pays quadratically and scatter pays linearly
protagDepth(TT,D) :- query(t), protagBeat(TT), depth(TT,D).
#maximize { 1@4,TT,D : protagDepth(TT,D) }.

deepestChain(D) :- protagDepth(_,D), not protagDepth(_,D+1).
#show deepestChain/1.

% every holder of the opposition role must oppose: at least one
% serious clash the domain does not dismiss (a bystander is not a
% role)
hasClash(A) :- roleClash(A,TT), not dismissedClash(A,TT).
:- query(t), antagonist(A), not hasClash(A).

% the dynamics: an EXCHANGE, not a monologue -- a spine beat scores
% only when the pair also carries a beat the other way; and each
% antagonist so engaged bids once, worth several exchanges, so a
% second contested front outbids one front dug deeper
spineBeatFrom(A,B,T) :- directed(_,A,B,T), protagonist(A), antagonist(B).
spineBeatFrom(A,B,T) :- directed(_,A,B,T), antagonist(A), protagonist(B).
answeredSpine(T) :- spineBeatFrom(A,B,T), spineBeatFrom(B,A,T2).
#maximize { 1@3,T : answeredSpine(T) }.
engagedAntagonist(A) :- antagonist(A), protagonist(F),
                        spineBeatFrom(F,A,_), spineBeatFrom(A,F,_).
#maximize { 4@3,A : engagedAntagonist(A) }.

#show spineBeat/1.
#show answeredSpine/1.
