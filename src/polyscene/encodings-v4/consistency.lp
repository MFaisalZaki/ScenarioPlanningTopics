%% consistency.lp -- internal consistency (v4, NEW).
%%
%% The scenario literature's second quality requirement, in its two
%% distinct halves:
%%
%% 1. SYNCHRONIC (state-wise): the consistency matrix of the German
%%    school (von Reibnitz; Gausemeier's scenario technique) --
%%    pairwise compatibility between the projections of key factors.
%%    The planner prevents contradictions reachable through action
%%    effects, but two individually-reachable states that are jointly
%%    absurd co-exist happily unless someone says otherwise. The
%%    matrix says otherwise, as DATA:
%%
%%      incompatible(V1, B1, V2, B2)      no state of the telling has
%%                                        boolean V1 at B1 while V2 is
%%                                        at B2 (B in {true, false})
%%      incompatibleAtLeast(V1,K1,V2,K2)  ...the numeric "both high"
%%                                        form: no state has V1 >= K1
%%                                        while V2 >= K2
%%
%%    Checked at EVERY state, t=0 included -- an initial state that
%%    violates the matrix is UNSAT outright, which is a finding about
%%    the world model, delivered loudly. Well-formedness is enforced
%%    (a row naming an unknown variable or a value outside
%%    {true,false} is UNSAT), the loud failure a constraint owes.
%%
%%    A free second service: the analyst's OTHER declarations are
%%    cross-checked against the matrix -- an end state or trend that
%%    contradicts a declared incompatibility is UNSAT before any
%%    story is told.
%%
%% 2. DIACHRONIC (story-wise): causal connectedness -- van der
%%    Heijden's "events connected by cause-effect logic", Aristotle's
%%    charge against the episodic plot. Every beat past the opener
%%    must be GROUNDED (chain.lp): it reads a standing mark an earlier
%%    beat wrote, leans on a resource an earlier beat moved, or is
%%    answered by a topic-declared narrative edge (chainEdge is an
%%    open bus). Two regimes, one knob:
%%
%%      -c connected=1 (default)  HARD: an ungrounded non-opening beat
%%                                is not a scenario. UNSAT is the
%%                                answer "no connected telling exists".
%%      -c connected=0            BUDGETED: the v3 `episodic` charge
%%                                in the `continuity` family instead
%%                                -- for domains whose support edges
%%                                the chain cannot yet see (the known
%%                                numeric-sum seam; missing narrative
%%                                edges). Map `continuity` into a pool
%%                                like any family.
%%
%% Reads planner facts (holds/3, variable/1, numval/3, numVariable/1),
%% chain.lp (grounded) and core (acted). Depends on tuning.lp
%% (connected, w_loose_thread).

#defined numval/3.        % the planner's numeric layer, absent in a
#defined numVariable/1.   % boolean-only task
#defined grounded/1.      % chain.lp

%% ========================================================================
#program base.

% well-formedness: a matrix row must name compiled variables and
% boolean values -- fail LOUD, not quiet
:- incompatible(V1,_,_,_), not variable(V1).
:- incompatible(_,_,V2,_), not variable(V2).
:- incompatible(_,B,_,_),  B != true, B != false.
:- incompatible(_,_,_,B),  B != true, B != false.
:- incompatibleAtLeast(V1,_,_,_), not numVariable(V1).
:- incompatibleAtLeast(_,_,V2,_), not numVariable(V2).

% the variables the matrix watches (keeps the at/3 projection tiny)
watched(V) :- incompatible(V,_,_,_).
watched(V) :- incompatible(_,_,V,_).

% the watched variables' reading at the initial state, closed-world
at(V,true,0)  :- watched(V), holds(V, value(V,true), 0).
at(V,false,0) :- watched(V), not holds(V, value(V,true), 0).

% the matrix, at the open
:- incompatible(V1,B1,V2,B2), at(V1,B1,0), at(V2,B2,0).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,0), numval(V2,X2,0),
   X1 >= K1, X2 >= K2.

%% ========================================================================
#program step(t).

at(V,true,t)  :- watched(V), holds(V, value(V,true), t).
at(V,false,t) :- watched(V), not holds(V, value(V,true), t).

% the matrix, at every state the telling passes through
:- incompatible(V1,B1,V2,B2), at(V1,B1,t), at(V2,B2,t).
:- incompatibleAtLeast(V1,K1,V2,K2), numval(V1,X1,t), numval(V2,X2,t),
   X1 >= K1, X2 >= K2.

%% ========================================================================
#program check(t).

% --- diachronic: one telling, not an anthology ---------------------------
% every beat either follows from an earlier beat's consequences
% (grounded) or starts a new thread; the opener is free
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.

% the hard regime (default): a further thread-start is not a scenario
:- connected = 1, query(t), acted(TT), not grounded(TT),
   firstBeat(TF), TT > TF.

% the budgeted regime: the v3 charge, verbatim. "Episodic" after
% Aristotle, Poetics IX: a plot whose episodes "succeed one another
% without probable or necessary sequence". The weight const keeps its
% historical name (w_loose_thread).
implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
    connected != 1, query(t), acted(TT), not grounded(TT),
    firstBeat(TF), TT > TF.
