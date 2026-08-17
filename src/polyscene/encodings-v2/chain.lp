%% chain.lp -- the causal chain, mechanism only (v2).
%%
%% Which beat leans on which earlier beat, and how deep the resulting
%% chains run. Derives depth/2 but does NOT bid on it (roles.lp pays for
%% depth). Owns one charge of its own: episodic, the continuity
%% implausibility for a beat that starts a fresh thread past the opener.
%%
%% Reads planner predicates (caused/3, modified/2, occurs/2,
%% precondition/3, numEffect/3, numAssign/3, numPrecondition/4, and the
%% disjunctive layer's orDisjunct/5 + orDisjunctFails/4) and the
%% interface (resourceOf). Builds on reification (actor) and core
%% (acted). Depends on tuning.lp (w_loose_thread, chain_or).
%%
%% chainEdge/2 is a shared bus: this module writes the mechanical edge
%% (supports); the topic -- and in v2 the driver bus (drivers.lp) --
%% write narrative edges. Both feed depth/2.
%%
%% V1's KNOWN SEAM, CLOSED: precondition/3 lists only an action's
%% CONJUNCTIVE preconditions, so in v1 a beat licensed through a
%% disjunctive condition (the compiler's orGroup/orDisjunct vocabulary)
%% grounded no support edge from that condition -- a cut-aid licensed
%% by standing hostility no longer answered the beat that opened the
%% hostility. V2 derives the missing edge: each boolean literal of
%% each HOLDING disjunct of a required (top-level) group grounds a
%% support edge from the beat whose standing mark keeps it true (the
%% conjunctive rule's exact analog). Numeric disjunct literals stay
%% out -- unlike a numeric precondition, a disjunct's numeric read may
%% sit on a non-holding branch, and a false support edge would let a
%% beat evade the episodic charge. `-c chain_or=0` restores the v1
%% chain exactly.
%%
%% Still-open numeric seam (inherited from v1): readsNumeric below
%% recognizes only single-fluent comparison sides (expr(V,C)); a guard
%% comparing a SUM of fluents compiles to expr(sum(...),C), whose
%% "variable" never joins wroteNumeric, so such a beat grounds no
%% numeric support edge. Closing it means unpacking the sum's terms --
%% a deliberate widening, not made in passing.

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

% the disjunctive edge (the closed seam): the beat's or-condition is
% satisfied through a holding disjunct one of whose literals is an
% earlier beat's standing mark. The orGroup(A,G) literal holds the
% edge to TOP-LEVEL groups -- the ones the occurs constraint actually
% forces -- so a nested subgroup (declared without orGroup, required
% only through its parent disjunct) that happens to hold while its
% parent fails grounds no edge from a branch that never licensed the
% beat
supports(T1,t) :- chain_or = 1, occurs(A,t), orGroup(A,G),
                  orDisjunct(A,G,D,V,Val), not orDisjunctFails(A,G,D,t),
                  standingWrite(V,Val,T1,t-1).

% a nonzero delta writes an UNBOUNDED variable unconditionally; on a
% declared scale (numBound -> bounded, scenario-core.lp) the delta
% saturates, so the write only counts where the number actually moved
% -- a beat pounding a saturated bound left no mark for a later beat
% to answer.
wroteNumeric(V,t)  :- occurs(A,t), numEffect(A,V,D), D != 0, not bounded(V).
wroteNumeric(V,t)  :- caused(V,Val,t), numVariable(V), bounded(V),
                      not holds(V,Val,t-1).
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
% beat one edge past a depth-D beat runs D+1 deep. The TT < t guard
% holds every edge to strictly backward in time -- chainEdge is an
% open bus the topic also writes, and one forward or self edge would
% otherwise make this recursion unbounded at grounding
depth(t,1)   :- acted(t).
depth(t,D+1) :- chainEdge(TT,t), depth(TT,D), TT < t.

%% ========================================================================
#program check(t).

% --- continuity: a story is one telling, not an anthology ---------------------
% every beat either follows from an earlier beat's consequences
% (grounded) or starts a new thread; the opener is free, every
% further thread-start pays
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
% "episodic" after Aristotle, Poetics IX: a plot whose episodes
% "succeed one another without probable or necessary sequence".
% The weight const keeps its historical name (w_loose_thread).
implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.
