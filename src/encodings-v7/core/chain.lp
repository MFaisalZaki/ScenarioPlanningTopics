%% chain.lp -- the causal chain, mechanism only.
%%
%% Which beat leans on which earlier beat, and how deep the resulting
%% chains run. Derives depth/2 but does NOT bid on it (roles.lp pays for
%% depth). Owns one charge of its own: episodic (was loose_thread), the continuity
%% implausibility for a beat that starts a fresh thread past the opener.
%%
%% Reads planner predicates (caused/3, modified/2, occurs/2,
%% precondition/3, numEffect/3, numAssign/3, numPrecondition/4) and the
%% interface (resourceOf). Builds on reification (actor) and core
%% (acted). Depends on tuning.lp (w_loose_thread).
%%
%% chainEdge/2 is a shared bus: this module writes the mechanical edge
%% (supports); the topic writes narrative edges. Both feed depth/2.

%% ========================================================================
#program base.

% numeric reads, for the causal chain: which numeric variables an
% action's guards lean on
readsNumeric(A,V) :- numPrecondition(A,_,expr(V,_),_), V != none.
readsNumeric(A,V) :- numPrecondition(A,_,_,expr(V,_)), V != none.

%% ========================================================================
#program step(t).

% the causal chain: T1 wrote (V, Val) and nothing has touched V since
% -- as of t, T1's mark still stands; the beat at t is grounded when
% it reads a standing mark or leans on a resource an earlier beat
% moved

% REQUIREMENT A merge: written/2 is the planner's modified/2 restricted
% to non-numeric variables. The monolith derived it straight from
% caused/3:
%     written(V,t) :- caused(V,_,t), not numVariable(V).
% but the planner already projects the same thing --
%     modified(Variable, t) :- caused(Variable, Value, t).   % sequential-horizon.lp, step(t)
% -- and modified(V,t) holds for exactly the V with some caused(V,_,t),
% so building on modified/2 derives an identical written/2 without
% re-projecting caused/3. (standingWrite below is deliberately NOT
% merged: it carries the writing timestep as provenance, which the
% planner's holds/3 inertia does not.)
written(V,t)     :- modified(V,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0.
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).
% a numeric read grounds the beat on the earlier beat that moved it --
% EXCEPT a SELF-INFLICTED one: a repeat actor reading its OWN resource
% (a capacity gate) after it earlier spent that same resource is leaning
% on a self-attribute, not answering an earlier beat. The cross-actor
% case is kept -- surrendering because ANOTHER's sanctions ruined you
% still grounds, since the mover and the reader differ. resourceOf/2
% (which numeric variable is whose) is the domain's; absent it, nothing
% is excluded and the chain behaves as before.
selfInflictedNumeric(V,T1,t) :- actor(C,t), actor(C,T1), resourceOf(V,C).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t,
                  not selfInflictedNumeric(V,T1,t).
grounded(t)    :- supports(_,t).

% the chain: the domain's ledger supplies the narrative edges (a
% driver citing the told beat it answers); the mechanical edge is the
% causal chain -- the beat reads a standing mark an earlier beat left
chainEdge(TT,t) :- supports(TT,t).
% chain depth, downward closed: every beat is a chain of one, and a
% beat one edge past a depth-D beat runs D+1 deep (edges point
% strictly backward in time, so the recursion is stratified)
depth(t,1)   :- acted(t).
depth(t,D+1) :- chainEdge(TT,t), depth(TT,D).

%% ========================================================================
#program check(t).

% --- continuity: a story is one telling, not an anthology ---------------------
% every beat either follows from an earlier beat's consequences
% (grounded) or starts a new thread; the opener is free, every
% further thread-start pays
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
% GROUNDING (v6): reason term "episodic" (was loose_thread) after Aristotle, Poetics part IX --
% a plot whose episodes "succeed one another without probable or necessary sequence"; see GROUNDING.md.
% Only the reason term is renamed; the weight const w_loose_thread and the family (continuity) are unchanged.
implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.
