%% roles.lp -- the cast's role objectives and tickets (v2).
%%
%% The story's shape as a contest: the protagonist question (depth,
%% the top tier), the exchange objective, the opposition ticket every
%% antagonist must punch -- and NEW in v2, the supporting cast's
%% ticket and bids, which v1 left entirely to the topic.
%%
%% Depends on chain.lp -- this is where the depth the chain derives is
%% paid for. Reads the interface (protagonist, antagonist, directed,
%% actionIntensity, dismissedClash, supporter, helpBeat, spineHelp,
%% disloyal), reification (involved) and chain (depth). Depends on
%% tuning.lp (serious_intensity, the tier and weight consts). Reads
%% roleClash/2 back from the topic's dismissedClash rule; drop this
%% module and that topic rule goes quiet (roleClash is #defined in
%% interface.lp).
%%
%% The supporting-cast contract: the ENGINE owns the ticket (a
%% declared supporter must actually help), the loyalty exclusion (a
%% supporter never moves against the protagonist) and the bids; the
%% DOMAIN owns what helping MEANS (helpBeat / spineHelp / disloyal
%% read the domain's classes, so they are topic-supplied) and how
%% supporters are elected. A topic that fills none of them keeps
%% exactly the v1 behavior.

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

% the supporting cast turns on no one
:- supporter(C), disloyal(C,t).

%% ========================================================================
#program check(t).

% the protagonist question outranks the stack: the DEEPEST telling
% wins -- each protagonist beat bids once per rung of its chain, so
% depth pays quadratically and scatter pays linearly
protagDepth(TT,D) :- query(t), protagBeat(TT), depth(TT,D).
#maximize { 1@tier_depth,TT,D : protagDepth(TT,D) }.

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
#maximize { w_exchange@tier_engage,T : answeredSpine(T) }.
engagedAntagonist(A) :- antagonist(A), protagonist(F),
                        spineBeatFrom(F,A,_), spineBeatFrom(A,F,_).
% the `ant` tag keeps this element distinct from the supporter bid
% below even when a retune sets w_engaged = w_supporter (identical
% weighted tuples would otherwise merge and one bid would be lost).
% The supporter elements stay untagged ON PURPOSE: a topic carrying
% its own copy of the supporter bid (the v1 pattern) must produce the
% SAME ground element so the two dedupe instead of double-counting.
#maximize { w_engaged@tier_engage,ant,A : engagedAntagonist(A) }.

% the supporting cast's ticket and bids: every declared supporter must
% have helped somewhere; a supporter engaged ON the focal quarrel bids
% once, and each spine-help beat bids too -- so a helper that opens a
% channel in beat 1 and vanishes is worth less than one that stays
hasHelped(C) :- helpBeat(C,_).
:- query(t), supporter(C), not hasHelped(C).
engagedSupporter(C) :- supporter(C), spineHelp(C,_).
#maximize { w_supporter@tier_engage,C : engagedSupporter(C) }.
#maximize { w_spine_help@tier_engage,C,TT : spineHelp(C,TT) }.

#show spineBeat/1.
#show answeredSpine/1.
