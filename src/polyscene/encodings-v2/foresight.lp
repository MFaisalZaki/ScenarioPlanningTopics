%% foresight.lp -- the analyst's instruments, borrowed from strategic
%% foresight practice (v2, NEW).
%%
%% The Centre for Strategic Futures' handbook "Thinking About Tomorrow:
%% A Handbook for Strategic Foresight" (csf.gov.sg/thinking-about-tomorrow)
%% describes, around the scenario generation this engine already does,
%% the instruments a foresight exercise runs WITH its scenarios. Three
%% of them have exact logic-program counterparts, and each is an
%% analyst's standing question, so each arrives as DATA: declared per
%% run through the facts channel, inert when absent.
%%
%% 1. BACKCASTING -- in the handbook's own terms, "defining a desired
%%    or feared future, and then working backwards to identify the
%%    policies or programmes that will connect the present to the
%%    future." anchor/2 (with its numeric forms) names that future: a
%%    hard condition on the state the telling CLOSES in. Everything
%%    else stands -- the realism families still gate the path, the
%%    objective stack still picks the best telling among those that
%%    arrive -- so the answer is the soundest story that reaches the
%%    named tomorrow: backcasting exactly. An anchor no admissible
%%    story can reach is UNSAT, and that is an answer, not an error:
%%    the world as modeled admits no sound path there.
%%
%% 2. WIND-TUNNELLING / WAR-GAMING -- strategies "explored within a
%%    fictional scenario game": pin the moves a strategy commits to
%%    (enact/2, enactOn/4), bar the moves it forswears (refrain/1,
%%    refrainOn/3), bench an actor entirely (mute/1) -- then generate.
%%    Under a spread the run returns k distinct futures AROUND the
%%    pinned strategy, which is the tunnel: the strategy is tested
%%    against a set of contrasting futures, not against the single
%%    story a forecaster would pick.
%%
%% 3. SIGNPOSTS (early-warning indicators) -- a foresight exercise ends
%%    with monitoring: which observable events would tell the analyst
%%    that THIS scenario is the one unfolding. The causal chain already
%%    carries the answer, so signpost/1 is a pure read-out: the beats
%%    the story's close depends on -- the anchored future's standing
%%    writes when a future is anchored, the closing beat otherwise --
%%    closed backwards over chainEdge. Derives atoms and nothing else:
%%    loading it cannot change which stories are told.
%%
%% (The handbook's fourth borrowing -- wild cards and black swans,
%% which Scenario Planning Plus exists to reach -- is a pair of tuning
%% knobs on the existing budget machinery, not a rule: see `stress` and
%% `polish_sign` in tuning.lp / budget.lp.)
%%
%% Reads planner predicates (holds/3, numval/3, occurs/2), core
%% (acted), reification (eventName, actor, directed -- #defined in
%% interface.lp) and chain.lp (standingWrite, wroteNumeric, chainEdge
%% -- #defined below, so a subset load without chain.lp leaves the
%% signpost read-out quiet instead of unground). Needs no consts. The
%% analyst predicates themselves are #defined in interface.lp.

#defined standingWrite/4. % chain.lp
#defined wroteNumeric/2.  % chain.lp
#defined numval/3.        % the planner's numeric layer, absent in a
                          % boolean-only task

%% ========================================================================
#program base.

% is any future anchored at all? (switches the signpost roots below)
anyAnchor :- anchor(_,_).
anyAnchor :- anchorAtLeast(_,_).
anyAnchor :- anchorAtMost(_,_).

#show signpost/1.

%% ========================================================================
#program check(t).

%% ---- backcasting: the telling must close in the named future -----------
% boolean: the compiled variable V closes true / closes false. The
% closed world is read through `not holds(...true...)`, so an anchor
% needs no explicit false atom to check against -- and an anchor that
% names no compiled variable at all is UNSAT, the loud failure a
% CONSTRAINT owes (unlike a read-back, which is entitled to go quiet).
:- query(t), anchor(V,true),  not holds(V, value(V,true), t).
:- query(t), anchor(V,false),     holds(V, value(V,true), t).

% numeric: V closes at or above / at or below the stated level
anchorFloorMet(V,K) :- query(t), anchorAtLeast(V,K), numval(V,X,t), X >= K.
anchorCeilMet(V,K)  :- query(t), anchorAtMost(V,K),  numval(V,X,t), X <= K.
:- query(t), anchorAtLeast(V,K), not anchorFloorMet(V,K).
:- query(t), anchorAtMost(V,K),  not anchorCeilMet(V,K).

%% ---- wind-tunnelling: the strategy under test, pinned ------------------
% the scripted move: the exact compiled action A IS the beat at TT. A
% pin the world cannot execute -- preconditions fail, TT outside the
% told window, a term that names no action -- is UNSAT: the strategy
% does not survive contact with the world, which is what the tunnel
% is for.
:- query(t), enact(A,TT), not occurs(A,TT).

% ...and its class-level form, on the principals' normal form: some
% C-class beat by S on T at beat TT. (Classes exempt from directed/4
% -- broker classes, dyadExempt -- are pinned through enact/2.)
:- query(t), enactOn(C,S,T,TT), not directed(C,S,T,TT).

% the forsworn move: no beat of class C is told at all / by S on T
:- query(t), refrain(C),       eventName(C,_).
:- query(t), refrainOn(C,S,T), directed(C,S,T,_).

% the benched actor: A initiates no beat -- the withdrawal probe
% ("what does the week look like if A sits it out?")
:- query(t), mute(A), actor(A,_).

%% ---- signposts: the beats to watch for ---------------------------------
% roots: with a future anchored, the writes that STAND at the close
% and satisfy it -- for a numeric anchor, every beat that moved the
% watched number (the standing value of a number has no single writer,
% so the whole of its motion is the honest watch-list)...
signRoot(TT) :- query(t), anchor(V,true),  standingWrite(V, value(V,true),  TT, t).
signRoot(TT) :- query(t), anchor(V,false), standingWrite(V, value(V,false), TT, t).
signRoot(TT) :- query(t), anchorAtLeast(V,_), wroteNumeric(V,TT).
signRoot(TT) :- query(t), anchorAtMost(V,_),  wroteNumeric(V,TT).

% ...with no anchor, the closing beat: the story's own destination.
% (An anchored future the opening state already satisfies -- nothing
% ever wrote it -- roots nothing: the future is already here and
% there is nothing to watch for.)
signRoot(TL) :- query(t), not anyAnchor, TL = #max{ TT : acted(TT) }, acted(TL).

% the watch-list: the chain, closed backwards from the roots -- every
% told beat the close leans on, however indirectly. chainEdge is the
% open bus (mechanical support, driver citations, the topic's own
% edges), so the signposts follow exactly the edges depth climbs.
signpost(TT) :- signRoot(TT).
signpost(TT) :- signpost(T2), chainEdge(TT,T2), TT < T2.
