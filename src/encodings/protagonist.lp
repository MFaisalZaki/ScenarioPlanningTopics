%% protagonist.lp -- the protagonist: whose story is this?
%%
%% The driver names a protagonist (focalCountry/1, from --focal) and
%% the TOP objective tier (@4) maximizes the DEPTH of its story: the
%% driver chain. A beat CHAINS from an earlier beat when its driver
%% cites that beat (motive.lp's chain ledger -- pressure answered, a
%% hand reciprocated, a broker's channel used, a fallen government
%% answered) or when it reads a mark the earlier beat left on the
%% world (generate.lp's supports). Each protagonist beat bids once
%% per rung of its chain, so a five-beat spiral pays 1+2+3+4+5 and
%% five scattered gestures pay 5: one driver triggering the next
%% outbids touching many counterparts once. Breadth -- the old @4
%% question, how many counterparts end the window net-changed -- is
%% demoted to the world tier (@1): a tiebreak, no longer the
%% question. Without a focalCountry fact the record-gated election
%% below crowns one instead: every story has exactly one protagonist.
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
%% Priorities: protagonist depth @4 > antagonist spine @3 >
%% stakes and cast @2 > world breadth (the protagonist's own
%% window riding the same tier, demoted) @1 > ordinariness @0.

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

#program step(t).

% the chain: motive.lp's chain ledger supplies the narrative edges
% (a driver citing the told beat it answers); the mechanical edge is
% generate.lp's causal chain -- the beat reads a standing mark an
% earlier beat left
chainEdge(TT,t) :- supports(TT,t).

% chain depth, downward closed: every beat is a chain of one, and a
% beat one edge past a depth-D beat runs D+1 deep (edges point
% strictly backward in time, so the recursion is stratified)
depth(t,1)   :- acted(t).
depth(t,D+1) :- chainEdge(TT,t), depth(TT,D).

% the beats that bid: the protagonist stands anywhere in the beat
protagBeat(t) :- involved(F,t), protagonist(F).

#program check(t).

% a counterpart the window moved: the protagonist's standing with
% B reads
% net-different at the close, in any standing relation, either
% direction
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,F,B), country(B), B != F.
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,B,F), country(B), B != F.

% the protagonist question outranks the stack: the DEEPEST telling
% wins -- each protagonist beat bids once per rung of its chain, so
% depth pays quadratically and scatter pays linearly; the
% antagonist's spine (@3, antagonist.lp), then stakes and cast, pick
% among the deepest tellings
protagDepth(TT,D) :- query(t), protagBeat(TT), depth(TT,D).
#maximize { 1@4,TT,D : protagDepth(TT,D) }.

% breadth, demoted to the world tier: among equally deep tellings,
% still prefer the window that moved more counterparts
#maximize { 1@1,B : protagonistMoved(B) }.

% ...and the report: which counterparts moved, and how deep the
% chain runs (each beat's rung set is contiguous from 1, so the
% union's frontier is the maximum -- pure diagnosis, nothing joins
% on either)
deepestChain(D) :- protagDepth(_,D), not protagDepth(_,D+1).
#show protagonistMoved/1.
#show deepestChain/1.
