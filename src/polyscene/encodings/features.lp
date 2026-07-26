%% features.lp -- diversity instrumentation: one derived vector per telling.
%%
%% Each rule below emits feature(Axis, Value) atoms characterizing the
%% finished story along one axis a SET of scenarios could be spread
%% across. The module derives atoms and NOTHING else: no constraint, no
%% objective, no predicate but feature/2 itself. Adding it cannot
%% change which stories are generated or the optimization vector at any
%% priority level -- it is pure read-out.
%%
%% Every feature is a WHOLE-STORY property, so every rule lives in
%% check(t) and is guarded by query(t): the guard ties the vector to the
%% horizon the story is actually judged at, so a check(t) instantiated at
%% more than one horizon still yields one vector per story rather than
%% one per grounded horizon.
%%
%% Only the ENGINE-GENERIC axes live here -- rules reading nothing but
%% the reification schema (eventName via the interface) and
%% engine-derived predicates (acted, castMember, interacted,
%% relationShifted, protagonist, antagonist). Axes that read the
%% topic's tonal vocabulary (actionSign, the stance ladder) belong to
%% the topic's own encoding -- cameo's live in geopolitics.lp. A topic
%% extends the vector by emitting feature/2 atoms of its own; the
%% #show below publishes them all.
%%
%% Whole-story quantities deliberately NOT derived here, because the
%% model reports them already:
%%   - the implausibility total and the premise count: the @-1 and @0
%%     components of the cost vector (and abduction.lp shows the
%%     posited premise itself as assumption/1);
%%   - the protagonist's chain depth: shown as deepestChain/1 (roles.lp);
%%   - which families fired: a projection of the shown implausibility/4.
%% Beyond redundancy there is a grounding law here: an assignment
%% aggregate grounds one candidate rule instance per possible value,
%% each carrying its whole element list, so aggregate keys must stay
%% O(horizon) -- count beats, never raw (beat, class, pair) tuples, and
%% never sum open-ended weights (the grounding blowup of 2026-07).
%%
%% Each axis is classified FREE (the objective is indifferent to it above
%% the @-1 tiebreak) / CONTESTED (a story tier has a real preference).
%%
%% MANY tellings, not one: diversity is subjective, so which axes
%% separate two scenarios is the caller's call, given as data. Every
%% axis declares itself with a featureAxis/1 fact beside its rule
%% (topics declare theirs the same way); the driver raises the
%% spreadAxis/1 external for the chosen axes and behaviour/2 unifies
%% their values into ONE atom set -- the telling's fingerprint on the
%% axes asked for. The driver enumerates by BAN-AND-RE-SOLVE: it reads
%% each round's behaviour/2 back off the model, adds an integrity
%% constraint forbidding exactly that fingerprint, and solves again, so
%% every round is a full optimizing solve over what is left. Each
%% telling is therefore the best story with a NEW fingerprint, not a
%% story told with the objectives switched off. With no axis raised
%% behaviour/2 is empty, the driver stops after one round, and the
%% solve is the ordinary single-story one.
%%
%% #project below is for the OTHER consumer: a standalone projective
%% enumeration (`clingo --project ...`) of the distinct fingerprints.
%% clingo does not project unless asked, so the directive is inert in
%% the driver's own loop.

%% ========================================================================
%% the behaviour contract (base: static axis table, projection kernel)

#external spreadAxis(A) : featureAxis(A).

behaviour(A,V) :- spreadAxis(A), feature(A,V).
#project behaviour/2.
#show behaviour/2.

featureAxis(story_length; class_variety; cast_size;
            dyads_touched; relation_kinds; protagonist; antagonist).

%% ========================================================================
#program check(t).

%% ---- structural -------------------------------------------------------------

% [CONTESTED @4/@2/@1] how many beats the telling tells
feature(story_length, N) :- query(t), N = #count{ TT : acted(TT) }.

% [FREE] how many distinct event classes the telling draws on
feature(class_variety, N) :- query(t), N = #count{ N2 : eventName(N2,TT) }.

%% ---- participant ------------------------------------------------------------

% [CONTESTED @2] how many actors were really IN the story
feature(cast_size, N) :- query(t), N = #count{ C : castMember(C) }.

%% ---- relational -------------------------------------------------------------

% [CONTESTED @4/@3/@1] distinct principal pairs that shared any beat
feature(dyads_touched, N) :- query(t), N = #count{ SS,T2 : interacted(SS,T2,TT), SS < T2 }.

% [FREE] distinct dyadic relation TYPES that changed (projection of breadth)
feature(relation_kinds, N) :- query(t), N = #count{ R : relationShifted(R,_,_) }.

%% ---- categorical ------------------------------------------------------------

% [CONTESTED (election)] whose story this is
feature(protagonist, F) :- query(t), protagonist(F).

% [CONTESTED (election)] the opposing force
feature(antagonist, A) :- query(t), antagonist(A).

%% ========================================================================
#show feature/2.
