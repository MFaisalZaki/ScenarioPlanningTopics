%% fable.lp -- the fable's own topic rules: what the engine needs
%% beyond the PDDL and beyond the craft pack.
%%
%% Deliberately thin, and thinner than winedark's: the craft pack now
%% owns everything that is CRAFT (the closing law, the axes, the
%% climax), so what is left here is only the engine plumbing every
%% topic owes -- who did what to whom, who is a stranger to whom --
%% plus the two world-agnostic blocks winedark grew that have not yet
%% moved into the engine (the retell seam and loop-freedom), carried
%% verbatim. This file names no schema, no object and no fluent; the
%% vocabulary arrives as data in fable-facts.lp.

#defined focalHero/1.
#defined agent/1.
#defined tieFluent/1.
#defined directedPos/3.

#program base.

%% the protagonist is nominated, not elected: this is Scrap's story
%% and the domain says so.
protagonist(H) :- focalHero(H).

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
%% A standing relation here is: owing Scrap a favour, or having
%% history with her. The weather is deliberately NOT an agent, so the
%% norther can do what it likes to whom it likes and the contact
%% family has nothing to say -- the world is entitled to its
%% coincidences (rule 19 prices only the kind that rescue).
tie(A, B, t) :- protagonist(A), tieFluent(F), holds1(F, B, t).
tie(B, A, t) :- tie(A, B, t).

%% ========================================================================
%% Retell: fork a told story where the SOLVER chooses the cut.
%% Carried verbatim from topics/winedark/winedark.lp -- world-agnostic,
%% waiting to move into the engine.

#program base.
agree(0).

#program step(t).
#external seedBeat(A, t) : action(A).
agree(t) :- agree(t-1), seedBeat(A, t), occurs(A, t).

#program check(t).
cutDepth(C) :- query(t), C = #max { T : agree(T) }.
#maximize { C@5 : cutDepth(C) }.

%% ========================================================================
%% No state revisited. Also carried verbatim from winedark.lp: a
%% telling that returns to a board it has already stood on is a boat
%% circling, not a story.

#program base.
timePoint(0).

#program step(t).
timePoint(t).
stateDiffers(T, t) :- holds(X, value(X,true), t),
                      not holds(X, value(X,true), T), timePoint(T), T < t.
stateDiffers(T, t) :- holds(X, value(X,true), T),
                      not holds(X, value(X,true), t), timePoint(T), T < t.
:- timePoint(T), T < t, not stateDiffers(T, t).
