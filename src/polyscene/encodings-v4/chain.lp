%% chain.lp -- the causal chain, mechanism only (v4).
%%
%% Which beat leans on which earlier beat. Derives supports/grounded/
%% chainEdge and NOTHING else: no charge, no objective. Two readers so
%% far -- consistency.lp (diachronic internal consistency: every
%% non-opening beat must be grounded) and relevance.lp (the strict
%% form's backward closure). The depth/2 derivation and its objective
%% return with the roles layer.
%%
%% Reads planner predicates (caused/3, modified/2, occurs/2,
%% precondition/3, numEffect/3, numAssign/3, numPrecondition/4, and the
%% disjunctive layer's orDisjunct/5 + orDisjunctFails/4) and the
%% interface (resourceOf). Builds on reification (actor). Depends on
%% tuning.lp (chain_or).
%%
%% chainEdge/2 is a shared bus: this module writes the mechanical edge
%% (supports); the topic -- and the driver bus, when re-admitted --
%% write narrative edges.
%%
%% The disjunctive seam (closed in v2) is kept: a beat licensed
%% through a disjunctive condition grounds a support edge from each
%% HOLDING disjunct of a required (top-level) group. `-c chain_or=0`
%% restores the conjunctive-only chain.
%%
%% Still-open numeric seam (inherited): readsNumeric below recognizes
%% only single-fluent comparison sides (expr(V,C)); a guard comparing
%% a SUM of fluents grounds no numeric support edge. Closing it means
%% unpacking the sum's terms -- a deliberate widening, not made in
%% passing.

#defined orGroup/2.
#defined orDisjunct/5.
#defined orDisjunctFails/4.
#defined bounded/1.       % scenario-core.lp defines it; #defined keeps
                          % a subset load without that module grounding
% the numeric planner layer is loaded per task; a boolean-only topic
% has none of these and the rules reading them must go quiet
#defined numPrecondition/4.
#defined numEffect/3.
#defined numAssign/3.
#defined numVariable/1.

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

% written/2: the planner already projects modified(V,t) from caused/3,
% so restricting that to non-numeric variables derives written/2
% without re-projecting caused/3. (standingWrite below is deliberately
% NOT folded into the planner's holds/3 inertia: it carries the
% writing timestep as provenance, which holds/3 does not.)
written(V,t)     :- modified(V,t), not numVariable(V).
standingWrite(V,Val,t,t)  :- caused(V,Val,t), not numVariable(V).
standingWrite(V,Val,T1,t) :- standingWrite(V,Val,T1,t-1), not written(V,t).
supports(T1,t) :- occurs(A,t), precondition(A,V,Val), standingWrite(V,Val,T1,t-1).

% the disjunctive edge: the beat's or-condition is satisfied through a
% holding disjunct one of whose literals is an earlier beat's standing
% mark. The orGroup(A,G) literal holds the edge to TOP-LEVEL groups --
% the ones the occurs constraint actually forces.
supports(T1,t) :- chain_or = 1, occurs(A,t), orGroup(A,G),
                  orDisjunct(A,G,D,V,Val), not orDisjunctFails(A,G,D,t),
                  standingWrite(V,Val,T1,t-1).

% a nonzero delta writes an UNBOUNDED variable unconditionally; on a
% declared scale (numBound -> bounded, scenario-core.lp) the delta
% saturates, so the write only counts where the number actually moved
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
wroteNumeric(V,t)  :- caused(V,Val,t), numVariable(V), bounded(V),
                      not holds(V,Val,t-1).
wroteNumeric(V,t)  :- occurs(A,t), numAssign(A,V,_).
% a numeric read grounds the beat on the earlier beat that moved it --
% EXCEPT a SELF-INFLICTED one: a repeat actor reading its OWN resource
% after it earlier spent that same resource is leaning on a
% self-attribute, not answering an earlier beat. resourceOf/2 (which
% numeric variable is whose) is the domain's; absent it, nothing is
% excluded.
selfInflictedNumeric(V,T1,t) :- actor(C,t), actor(C,T1), resourceOf(V,C).
supports(T1,t) :- occurs(A,t), readsNumeric(A,V), wroteNumeric(V,T1), T1 < t,
                  not selfInflictedNumeric(V,T1,t).
grounded(t)    :- supports(_,t).

% the chain: the domain's ledger supplies the narrative edges; the
% mechanical edge is the causal chain -- the beat reads a standing
% mark an earlier beat left
chainEdge(TT,t) :- supports(TT,t).
