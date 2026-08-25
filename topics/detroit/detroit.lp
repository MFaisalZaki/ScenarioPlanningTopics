%% detroit.lp -- the Detroit topic's own rules: the election, and the
%% engine plumbing every topic owes.
%%
%% The one thing here no other topic has needed: the PROTAGONIST IS
%% ELECTED, not nominated. The game has three playable characters, so
%% the world declares a menu (playable/1, data) and the solver picks
%% whose story each telling is -- the engine's roles and objectives
%% follow the elected hero, the braintrust pack's fortune track reads
%% the elected hero's own motives, and a spread on the engine's own
%% `protagonist` axis retells the same November three ways. The
%% antagonist follows the election through the foil/2 table: Connor's
%% story is opposed by Markus, Markus's by Connor, Kara's by Todd.
%%
%% Everything else is the standard topic plumbing, and this file names
%% no schema, object or fluent: the vocabulary arrives as data in
%% detroit-facts.lp. The deed/ladder axis blocks and the retell and
%% loop-freedom blocks are carried from topics/winedark/winedark.lp,
%% where they were grown.

#defined playable/1.
#defined foil/2.
#defined agent/1.
#defined tieFluent/1.
#defined tiePair/2.
#defined directedPos/3.
#defined deedAxis/2.
#defined ladderAxis/2.

#program base.

%% --- the election --------------------------------------------------------
1 { protagonist(P) : playable(P) } 1.
antagonist(B) :- protagonist(A), foil(A, B).

%% ========================================================================
#program step(t).

%% --- who did what to whom (the @directed table, read generically) -------
directed(N, A, B, t) :- event2(N,A,B,t),     directedPos(N,0,1), agent(A), agent(B).
directed(N, A, B, t) :- event3(N,A,B,_,t),   directedPos(N,0,1), agent(A), agent(B).
directed(N, A, C, t) :- event3(N,A,_,C,t),   directedPos(N,0,2), agent(A), agent(C).
directed(N, A, B, t) :- event4(N,A,B,_,_,t), directedPos(N,0,1), agent(A), agent(B).
directed(N, A, C, t) :- event4(N,A,_,C,_,t), directedPos(N,0,2), agent(A), agent(C).
directed(N, A, D, t) :- event4(N,A,_,_,D,t), directedPos(N,0,3), agent(A), agent(D).

%% --- who is a stranger to whom -------------------------------------------
%% Standing relations are the world's own table (tiePair: the household,
%% the partnership, Jericho's inner circle) plus anyone the elected
%% hero's tie fluents name. The authorities are deliberately not an
%% agent: the state may move against anyone without the contact family
%% having a view. The table holds from the OPENING state (base rule):
%% a beat-1 charge reads tie at t=0.
tie(A, B, t) :- tiePair(A, B).
tie(A, B, t) :- protagonist(A), tieFluent(F), holds1(F, B, t).
tie(B, A, t) :- tie(A, B, t).

#program base.
tie(A, B, 0) :- tiePair(A, B).
tie(A, B, 0) :- protagonist(A), tieFluent(F), holds1(F, B, 0).
tie(B, A, 0) :- tie(A, B, 0).

#program step(t).

%% ========================================================================
%% The deed axes and the ladder axis, carried from winedark.lp: what a
%% telling DID (the only kind of axis that can ask for an early fork),
%% and where the public ladder stands at the close.

done(N, t) :- eventName(N, t).
done(N, t) :- done(N, t-1).

#program check(t).
feature(A, yes) :- query(t), deedAxis(A, N), done(N, t).
feature(A, no)  :- query(t), deedAxis(A, N), not done(N, t).
feature(A, V)   :- query(t), ladderAxis(A, F), holds1(F, V, t).

%% ========================================================================
%% Retell: fork a told story where the SOLVER chooses the cut.
%% Carried verbatim from topics/winedark/winedark.lp -- world-agnostic,
%% waiting to move into the engine. This is what renders the game's
%% own flowchart: the fork walk retells a telling as deep as a
%% genuinely different story allows, and the weave of the results IS
%% the chapter graph.

#program base.
agree(0).

#program step(t).
#external seedBeat(A, t) : action(A).
agree(t) :- agree(t-1), seedBeat(A, t), occurs(A, t).

#program check(t).
cutDepth(C) :- query(t), C = #max { T : agree(T) }.
#maximize { C@5 : cutDepth(C) }.

%% ========================================================================
%% No state revisited. Also carried verbatim from winedark.lp.

#program base.
timePoint(0).

#program step(t).
timePoint(t).
stateDiffers(T, t) :- holds(X, value(X,true), t),
                      not holds(X, value(X,true), T), timePoint(T), T < t.
stateDiffers(T, t) :- holds(X, value(X,true), T),
                      not holds(X, value(X,true), t), timePoint(T), T < t.
:- timePoint(T), T < t, not stateDiffers(T, t).
