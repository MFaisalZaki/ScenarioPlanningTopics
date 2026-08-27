%% drivers.lp -- the driver bus, and the generic driver menu (v4).
%%
%% Motivation with provenance. v1 asked a topic to write THREE things
%% for every reason it found for a beat: driven/3 (to silence the
%% conciliation gate), drivenBy/2 (the shown ledger) and -- when the
%% reason cited an earlier beat -- chainEdge/2 (the narrative edge into
%% the causal chain). The cameo topic spells that as pairs of rules
%% with duplicated bodies, once per driver. v2 collapses the three into
%% ONE write on the driver/5 bus:
%%
%%   driver(S, T, Reason, Cites, t)
%%
%% where Cites is the told beat the reason leans on, or `none` for a
%% reason read off standing state. The bus rules below fan it out. The
%% v1 predicates stay open for direct writes, so nothing breaks.
%%
%% The GENERIC MENU (enable(drivers)) is the half of the cameo driver
%% menu that never named a domain fluent -- every driver expressible
%% in interface vocabulary alone. A topic that enables it keeps only
%% its irreducibly topical drivers (named fluents: leadership change,
%% domestic unrest, occupation, aid ties) and writes those to the bus.
%%
%% Reads the interface (directed, actionSign, actionIntensity via
%% world's shapes, capacity, stanceAt, motive via world's stakes,
%% brokerSymClass via world's brokered) and world.lp (warmBeat,
%% coerciveBeat, quarrelClosed, pressureStanding, liveMark,
%% affiliativeStake, interacted, maxStanceRank) and plausibility.lp
%% (motiveDriven -- backward-looking, so the recursion through
%% negation stays stratified by time). Depends on tuning.lp
%% (hurt_floor, strain_floor).

%% ========================================================================
#program base.

#show drivenBy/2.

%% ========================================================================
#program step(t).

%% ---- the bus ------------------------------------------------------------
driven(S,T,t)   :- driver(S,T,_,_,t).
drivenBy(t,R)   :- driver(_,_,R,_,t).
chainEdge(TT,t) :- driver(_,_,_,TT,t), TT != none, TT < t.

%% ---- the generic menu (enable(drivers)) ---------------------------------
%% Every driver below reads: a conciliatory beat S -> T at t, and a
%% reason. Reasons that cite a told beat carry its timestep and so
%% also thread the causal chain.

% the quarrel on record: T pressured S earlier (and no settlement has
% closed it since) -- S's warmth answers the pressure; or S's own
% campaign on T -- the thaw is S banking its gains
driver(S,T,told_pressure(T,S),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(T,S,TT), TT < t,
    not quarrelClosed(T,S,TT,t).
driver(S,T,own_campaign(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), coerciveBeat(S,T,TT), TT < t,
    not quarrelClosed(S,T,TT,t).

% standing pressure: T's posture on S is live now
driver(S,T,under_pressure(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), pressureStanding(T,S,t-1).

% the bond: one of the pair plays for good relations with the other
driver(S,T,bond(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(S,T).
driver(S,T,bond(T,S),none,t) :-
    enable(drivers), warmBeat(S,T,t), affiliativeStake(T,S).

% reciprocity: T warmed to S earlier, and that beat itself had a reason
driver(S,T,reciprocity(T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), warmBeat(T,S,TT), TT < t,
    motiveDriven(TT).

% the hurting stalemate, and its one-sided readings
driver(S,T,mutual_hurt(S,T),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X,t-1), X <= hurt_floor, capacity(T,Y,t-1), Y <= hurt_floor.
driver(S,T,told_losses(S),none,t) :-
    enable(drivers), warmBeat(S,T,t),
    capacity(S,X0,0), capacity(S,X1,t-1), X1 < X0.
driver(S,T,strain(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), capacity(S,X,t-1), X <= strain_floor.

% the board's geometry: a shared enemy; too many enemies; a second
% front already burning
foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(S,U,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), stanceAt(U,S,R,t-1), R >= hostile_rank.
foeOf(S,U,t) :- enable(drivers), agent(S), pressureStanding(U,S,t-1).
driver(S,T,common_foe(U),none,t) :-
    enable(drivers), warmBeat(S,T,t), foeOf(S,U,t), foeOf(T,U,t),
    U != S, U != T.
driver(S,T,encircled(S),none,t) :-
    enable(drivers), warmBeat(S,T,t), 3 <= #count{ U : foeOf(S,U,t) }.
topStance(S,U,t) :- enable(drivers), stanceAt(S,U,R,t-1), maxStanceRank(R).
topStance(S,U,t) :- enable(drivers), stanceAt(U,S,R,t-1), maxStanceRank(R).
driver(S,T,second_front(S,U),none,t) :-
    enable(drivers), warmBeat(S,T,t), topStance(S,U,t), U != T, U != S.

% the running thread: the pair already shared a beat that had a reason
driver(S,T,thread(S,T),TT,t) :-
    enable(drivers), warmBeat(S,T,t), interacted(S,T,TT), TT < t,
    motiveDriven(TT).

% the brokered channel: a mediation of the pair stands open, and the
% credit names the broker of the LATEST channel (an earlier broker
% never outranks a later one)
channelSuperseded(S,T,TT,t) :- enable(drivers), brokered(_,S,T,TT),
    brokered(_,S,T,TT2), TT < TT2, TT2 < t.
driver(S,T,brokered_channel(M),TT,t) :-
    enable(drivers), warmBeat(S,T,t), brokered(M,S,T,TT), TT < t,
    not channelSuperseded(S,T,TT,t).
