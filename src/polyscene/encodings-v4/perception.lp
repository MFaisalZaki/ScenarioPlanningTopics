%% perception.lp -- actors' beliefs, as a sparse divergence ledger
%% (v4, NEW).
%%
%% Until this layer every actor was omniscient: whatever stood in the
%% world, every actor could act on. But scenario work is, in Wack's
%% words, "the gentle art of reperceiving" -- what matters is the gap
%% between the world and the decision-maker's MENTAL MODEL of it (van
%% der Heijden); the IR literature calls the gap MISPERCEPTION
%% (Jervis), war-gaming calls the mechanics hidden information. This
%% module models exactly the gap, nothing else:
%%
%%   IN A TOLD SCENARIO, SEEING IS BELIEVING. Public beats are common
%%   knowledge; belief equals truth BY DEFAULT. The engine represents
%%   only the DIVERGENCES:
%%
%%     misperception(A, V, B, t)   actor A believes boolean V has
%%                                 value B, and is wrong.
%%
%% Misperceptions are BORN two ways:
%%   1. declared -- the analyst's instrument, believes(A, V, B): where
%%      it diverges from the initial state, the misperception stands
%%      from the open ("Russia believes the alliance will not
%%      respond"). Loud on a mis-spelled actor or variable.
%%   2. covert change -- the topic's table, covertClass(C): when a
%%      C-class beat flips V, actors who did not SEE the beat keep
%%      believing the old value. Default sight is the beat's
%%      INITIATOR only (fog of war: even the target may not know);
%%      sees/2 is an open bus the topic widens (detection,
%%      intelligence-sharing).
%%
%% ...and DIE by observation: a public change is common knowledge; a
%% witnessed covert change informs the witness; and contact with
%% reality corrects -- an actor whose own beat reads V learns V (and
%% is charged once, below). The correction moment is a first-class
%% read-back:
%%
%%     surprised(A, t)   the beat where A's world-model broke --
%%                       Wack's surprise, machine-marked.
%%
%% A misperception that a later change makes ACCIDENTALLY RIGHT dies
%% silently: the actor was never informed, merely lucky, and no
%% surprise is marked.
%%
%% One charge, one new family: acting on what you could not know.
%%
%%     implausibility(knowledge, unknowable(N,S), t, w_unknowable)
%%       the beat's precondition holds in truth, but its actor
%%       believes otherwise about a variable it reads. A charge, not
%%       a hard constraint -- a misperceiving actor CAN stumble into
%%       the right move; it is implausible, not impossible. The
%%       generative effect: the solver steers misperceiving actors
%%       into beats CONSISTENT with their false beliefs -- declare
%%       the blind spot and the actor behaves believably wrong.
%%
%% Grounding stays sparse: the ledger materializes only for variables
%% that CAN diverge -- those named in believes/3 rows plus those a
%% covert class can write.
%%
%% ROUND-1 LIMITS, deliberate: booleans only (numeric under- and
%% over-estimates need interval machinery); no nested beliefs ("A
%% believes B believes..."); no deception classes (beats that PLANT
%% false beliefs); the driver menu still reads the true world. Each
%% would build on this ledger.
%%
%% Reads task facts (action/1, postcondition/4, precondition/3,
%% variable/1, numVariable/1), planner state (holds/3, caused/3,
%% occurs/2), reification (eventName, actor -- and @base from
%% runtime.lp), the interface (agent, covertClass, believes) and
%% environment.lp's worldMoved (exogenous change is PUBLIC: the
%% contextual environment is common knowledge). Depends on tuning.lp
%% (w_unknowable).

#defined believes/3.      % interface: the analyst's instrument
#defined covertClass/1.   % interface: the topic's hidden classes
#defined postcondition/4. % the compiled task's effect table
#defined precondition/3.
#defined numVariable/1.
#defined worldMoved/2.    % environment.lp

%% ========================================================================
#program base.

% well-formedness, loud: a belief must name a principal and a compiled
% boolean variable
:- believes(A,_,_), not agent(A).
:- believes(_,V,_), not variable(V).
:- believes(_,V,_), numVariable(V).
:- believes(_,_,B), B != true, B != false.

% the watched set (sparse): declared divergences, plus every boolean a
% covert class can write (@base folds compiled variant suffixes)
beliefWatched(V) :- believes(_,V,_).
covertAction(action((N,A1)))           :- action(action((N,A1))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2)))        :- action(action((N,A1,A2))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3)))     :- action(action((N,A1,A2,A3))),
                                          C = @base(N), covertClass(C).
covertAction(action((N,A1,A2,A3,A4)))  :- action(action((N,A1,A2,A3,A4))),
                                          C = @base(N), covertClass(C).
beliefWatched(V) :- covertAction(A), postcondition(A,_,V,_),
                    not numVariable(V).

% SELF-KNOWLEDGE (round 2): an agent always perceives the variables
% it OWNS -- the FIRST-argument position, the codebase's
% first-parameter convention (a stance fluent (F,S,T) is S's stance).
% You know your own posture; you misperceive OTHERS' (Jervis) -- and
% deliberately NOT the second position: covert hostility TOWARD you
% is exactly what you miss (covert operations work because standing
% in the target seat grants no sight), and covertly planted unrest
% in your streets (discontent(pop, country)) is missed by the
% country until it manifests publicly. Governs the spontaneous
% (covert-spawn) channel only: the analyst may still DECLARE denial
% (believes/3 about an owned variable is honored -- leaders in
% denial are an instrument, not an accident).
selfFacing(A, variable((F,A)))   :- beliefWatched(variable((F,A))),   agent(A).
selfFacing(A, variable((F,A,B))) :- beliefWatched(variable((F,A,B))), agent(A).

% the declared divergence, standing from the open
misperception(A,V,true,0)  :- believes(A,V,true),  agent(A),
                              not holds(V, value(V,true), 0).
misperception(A,V,false,0) :- believes(A,V,false), agent(A),
                              holds(V, value(V,true), 0).

%% ========================================================================
#program step(t).

% default sight: the beat's initiator; the bus is open for the topic
% (detection rules, intelligence-sharing, briefed allies)
sees(A,t) :- actor(A,t).

% a watched boolean actually changing at t, split covert / public
% (exogenous change is public: everyone reads the contextual
% environment)
flipped(V,t)    :- beliefWatched(V), caused(V,Val,t), not holds(V,Val,t-1).
covertNow(t)    :- eventName(N,t), covertClass(N).
covertFlip(V,t) :- flipped(V,t), covertNow(t), not worldMoved(V,t).
publicFlip(V,t) :- flipped(V,t), not covertFlip(V,t).

% what A believed coming into the step: its standing misperception,
% else the truth as it stood
priorBelief(A,V,B,t)     :- misperception(A,V,B,t-1).
priorBelief(A,V,true,t)  :- beliefWatched(V), agent(A),
                            holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).
priorBelief(A,V,false,t) :- beliefWatched(V), agent(A),
                            not holds(V, value(V,true), t-1),
                            not misperception(A,V,_,t-1).

% wrongness against the truth at t
wrongAt(V,true,t)  :- beliefWatched(V), not holds(V, value(V,true), t).
wrongAt(V,false,t) :- beliefWatched(V), holds(V, value(V,true), t).

% BORN: an unseen covert change strands A on the old value -- unless
% the variable is A's own state (self-knowledge)...
misperception(A,V,B,t) :- covertFlip(V,t), agent(A), not sees(A,t),
                          priorBelief(A,V,B,t), wrongAt(V,B,t),
                          not selfFacing(A,V).
% ...and INERTIA: a standing misperception persists while wrong and
% uncorrected (a change that makes it accidentally right ends it
% silently -- lucky is not informed)
misperception(A,V,B,t) :- misperception(A,V,B,t-1), wrongAt(V,B,t),
                          not corrected(A,V,t).

% DIES by observation: a public change is common knowledge; a
% witnessed covert change informs the witness; contact with reality
% corrects (the actor's own beat reads V)
corrected(A,V,t) :- publicFlip(V,t), agent(A).
corrected(A,V,t) :- covertFlip(V,t), sees(A,t).
corrected(A,V,t) :- actor(A,t), occurs(Act,t), precondition(Act,V,_).

% the surprise: the beat where A's world-model broke
surprised(A,t) :- misperception(A,V,_,t-1), corrected(A,V,t).

% the knowledge charge: the beat's precondition holds in truth, but
% its actor believed otherwise about a variable it reads. Several
% misread variables in one beat merge into the beat's one charge.
implausibility(knowledge, unknowable(N,S), t, w_unknowable) :-
    occurs(Act,t), actor(S,t), eventName(N,t),
    precondition(Act,V,_), misperception(S,V,_,t-1).

% covertNow/1 is a read-back (declared in interface.lp): topics use it
% to exempt covert beats from answerability expectations -- a move the
% target never saw owes no answer
#show surprised/2.
#show misperception/4.
