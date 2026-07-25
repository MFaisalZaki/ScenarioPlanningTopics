%% features.lp -- diversity instrumentation: one derived vector per telling.
%%
%% Each rule below emits feature(Axis, Value) atoms characterizing the
%% finished story along one axis a SET of scenarios could be spread
%% across. The module derives atoms and NOTHING else: no constraint, no
%% objective, no predicate but feature/2 and the beat-sign projection
%% (beatSign/2) the tonal aggregates read. Adding it cannot
%% change which stories are generated or the optimization vector at any
%% priority level -- it is pure read-out.
%%
%% Every feature is a WHOLE-STORY property, so every rule lives in
%% check(t) and is guarded by query(t): the driver grounds several check
%% horizons at once, and an unguarded feature would compute once per
%% grounded horizon instead of once per story.
%%
%% Reads only the reification schema (eventName, involved, directed via
%% the interface), engine-derived predicates (acted, grounded, depth,
%% castMember, protagDepth, relationShifted, up/downshift,
%% interacted, implausibility, posit) and the role/interface predicates
%% (protagonist, antagonist, actionSign). No domain fluent, action class
%% or constant is named: swapping the topic file retargets every feature
%% with zero edits.
%%
%% Each axis is classified FREE (the objective is indifferent to it above
%% the @-1 tiebreak) / CONTESTED (a story tier has a real preference) /
%% NOT AN AXIS (a magnitude of story quality -- spreading on it just
%% manufactures bad stories).
%% Each rule is annotated with its class in one word.

%% ========================================================================
#program check(t).

%% ---- structural -------------------------------------------------------------

% [CONTESTED @4/@2/@1] how many beats the telling tells
feature(story_length, N) :- query(t), N = #count{ TT : acted(TT) }.

% [CONTESTED @4] the depth of the deepest chain the protagonist stands
% in; absent when no protagonist stands (the guard atom keeps the empty
% #max's #inf out of the feature vector -- same idiom as maxIntensity)
feature(protagonist_depth, D) :- query(t), D = #max{ DD : protagDepth(_,DD) },
                                 protagDepth(_,D).

% [FREE] how many distinct event classes the telling draws on
feature(class_variety, N) :- query(t), N = #count{ N2 : eventName(N2,TT) }.

%% ---- continuity (a quality measure, reported not spread) --------------------

% [NOT AN AXIS] beats that open a fresh thread instead of following on
feature(thread_starts, N) :- query(t), N = #count{ TT : acted(TT), not grounded(TT) }.

%% ---- temporal ---------------------------------------------------------------

% the beat-level projection the tonal and temporal aggregates read: one
% atom per (beat, sign) in place of the raw (TT,C,SS,T2) tuples. An
% assignment aggregate grounds one candidate rule instance per possible
% value, each carrying the whole element list -- over the raw tuples
% (thousands of candidate atoms at topic scale) that enumeration was
% the dominant cost of grounding the ENTIRE program; over beats the
% value range is O(horizon) and the enumeration is free.
beatSign(TT,G) :- directed(C,_,_,TT), actionSign(C,G).

% [FREE] where the coercive weight falls: summed timesteps of coercive
% (sign-pos) beats -- the same filter and key as coercive_beats below,
% so mass/count is a true centroid (0 if none)
feature(coercion_time_mass, S) :- query(t), S = #sum{ TT : beatSign(TT,pos) }.

%% ---- tonal ------------------------------------------------------------------

% [FREE] count of coercive (sign-pos) beats
feature(coercive_beats, N) :- query(t), N = #count{ TT : beatSign(TT,pos) }.

% [FREE] count of conciliatory (sign-neg) beats
feature(conciliatory_beats, N) :- query(t), N = #count{ TT : beatSign(TT,neg) }.

% [FREE] net stance drift over the telling: escalations minus deescalations
feature(net_stance_drift, V) :- query(t),
    V = #sum{ 1,SS,T2,TT : upshift(SS,T2,TT) ; -1,SS,T2,TT : downshift(SS,T2,TT) }.

% [FREE] sign of the opening beat (categorical: pos/neutral/neg)
feature(opening_sign, G) :- query(t),
    directed(C,SS,T2,TF), actionSign(C,G), TF = #min{ TT : acted(TT) }.

% [FREE] sign of the closing beat (categorical: pos/neutral/neg)
feature(terminal_sign, G) :- query(t),
    directed(C,SS,T2,TL), actionSign(C,G), TL = #max{ TT : acted(TT) }.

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

% [FREE (identity) / CONTESTED @0 (presence)] which premise, if any, was posited
feature(posited_premise, A) :- query(t), posit(A).

% [FREE] which implausibility families the telling incurred (projection of charge)
feature(family_fired, F) :- query(t), implausibility(F,_,_,_).

%% ---- quality read-outs (reported, NOT spread) -------------------------------

% [NOT AN AXIS] total implausibility spent: NOT derived here. It is
% exactly the @-1 ordinariness component of the cost vector every solve
% already returns (budget.lp's tiebreak tier) -- read it off model.cost.
% Deriving it as an atom makes gringo enumerate a candidate value per
% possible sum over every implausibility candidate in the program (tens
% of thousands, each instance dragging the full element list): the
% grounding blowup of 2026-07.

%% ========================================================================
#show feature/2.
