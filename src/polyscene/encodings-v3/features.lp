%% features.lp -- diversity instrumentation: one derived vector per
%% telling (v3).
%%
%% Each rule below emits feature(Axis, Value) atoms characterizing the
%% finished story along one axis a SET of scenarios could be spread
%% across. The module derives atoms and NOTHING else: no constraint, no
%% objective, no predicate but feature/2 itself (and its helpers).
%% Adding it cannot change which stories are generated or the
%% optimization vector at any priority level -- it is pure read-out.
%%
%% Every feature is a WHOLE-STORY property, so every rule lives in
%% check(t) and is guarded by query(t): the guard ties the vector to the
%% horizon the story is actually judged at.
%%
%% NEW in v2: the TONAL axes, which v1 left to the topic even though
%% they read nothing but interface vocabulary (actionSign, the stance
%% ladder, actionIntensity), are engine axes now -- every topic that
%% fills the sign/ladder interface gets them for free: coercive_beats,
%% conciliatory_beats, net_stance_drift, opening_sign, terminal_sign,
%% peak_intensity. Plus `premise`: WHICH premise the telling rides
%% (or none) -- spreading on it asks for one scenario per world-reading,
%% the analyst's counterfactual cut. Axes that read the topic's own
%% vocabulary (how the focal quarrel closed, who entered) stay topical.
%%
%% Grounding law (unchanged): an assignment aggregate grounds one
%% candidate rule instance per possible value, each carrying its whole
%% element list, so aggregate keys must stay O(horizon) -- count beats,
%% never raw (beat, class, pair) tuples, and never sum open-ended
%% weights.
%%
%% MANY tellings, not one: diversity is subjective, so which axes
%% separate two scenarios is the caller's call, given as data. Every
%% axis declares itself with a featureAxis/1 fact; the driver raises
%% the spreadAxis/1 external for the chosen axes and behaviour/2
%% unifies their values into ONE atom set -- the telling's fingerprint
%% on the axes asked for. The driver enumerates by BAN-AND-RE-SOLVE,
%% so every round is a full optimizing solve over what is left. With
%% no axis raised behaviour/2 is empty and the solve is the ordinary
%% single-story one.
%%
%% #project below is for the OTHER consumer: a standalone projective
%% enumeration (`clingo --project ...`) of the distinct fingerprints.

%% ========================================================================
%% the behaviour contract (base: static axis table, projection kernel).
%% The explicit #program base pins the part: in a concatenated dump the
%% previous file's final #program would otherwise leak into this block.
#program base.

#external spreadAxis(A) : featureAxis(A).

behaviour(A,V) :- spreadAxis(A), feature(A,V).
#project behaviour/2.
#show behaviour/2.

featureAxis(story_length; class_variety; cast_size;
            dyads_touched; relation_kinds; protagonist; antagonist).

% the tonal axes and the premise axis (NEW in v2)
featureAxis(coercive_beats; conciliatory_beats; net_stance_drift;
            opening_sign; terminal_sign; peak_intensity; premise).

% the arc axis (NEW in v3; see the rule below)
featureAxis(arc).

somePosit :- posit(_).

%% ========================================================================
#program check(t).

%% ---- structural -------------------------------------------------------------

% [CONTESTED] how many beats the telling tells
feature(story_length, N) :- query(t), N = #count{ TT : acted(TT) }.

% [FREE] how many distinct event classes the telling draws on
feature(class_variety, N) :- query(t), N = #count{ N2 : eventName(N2,TT) }.

%% ---- participant ------------------------------------------------------------

% [CONTESTED] how many actors were really IN the story
feature(cast_size, N) :- query(t), N = #count{ C : castMember(C) }.

%% ---- relational -------------------------------------------------------------

% [CONTESTED] distinct principal pairs that shared any beat
feature(dyads_touched, N) :- query(t), N = #count{ SS,T2 : interacted(SS,T2,TT), SS < T2 }.

% [FREE] distinct dyadic relation TYPES that changed (projection of breadth)
feature(relation_kinds, N) :- query(t), N = #count{ R : relationShifted(R,_,_) }.

%% ---- categorical ------------------------------------------------------------

% [CONTESTED (election)] whose story this is
feature(protagonist, F) :- query(t), protagonist(F).

% [CONTESTED (election)] the opposing force
feature(antagonist, A) :- query(t), antagonist(A).

%% ---- tonal (NEW in v2; read the interface's sign and ladder) ----------------

beatSign(TT,G) :- directed(C,_,_,TT), actionSign(C,G).

% [FREE] count of coercive (sign-pos) beats
feature(coercive_beats, N) :- query(t), N = #count{ TT : beatSign(TT,pos) }.

% [FREE] count of conciliatory (sign-neg) beats
feature(conciliatory_beats, N) :- query(t), N = #count{ TT : beatSign(TT,neg) }.

% [FREE] net stance drift over the telling: escalations minus deescalations
feature(net_stance_drift, V) :- query(t),
    V = #sum{ 1,SS,T2,TT : upshift(SS,T2,TT) ; -1,SS,T2,TT : downshift(SS,T2,TT) }.

% [FREE] sign of the opening beat (categorical: pos/neg)
feature(opening_sign, G) :- query(t),
    directed(C,SS,T2,TF), actionSign(C,G), TF = #min{ TT : acted(TT) }.

% [FREE] sign of the closing beat (categorical: pos/neg)
feature(terminal_sign, G) :- query(t),
    directed(C,SS,T2,TL), actionSign(C,G), TL = #max{ TT : acted(TT) }.

% [FREE] the hottest rung any beat reaches: brinkmanship-then-settlement
% and a simmer can share an end-state and are different scenarios
feature(peak_intensity, V) :- query(t),
    V = #max{ 0 ; L,TT : directed(C,_,_,TT), actionIntensity(C,L) }.

% [unprobed; coarsens net_stance_drift; NEW in v3] the ARC: which way the board
% moved, as a categorical story shape -- the scenario-set craft (a
% good set contrasts a rising future with a falling and a volatile
% one, cf. CSF's "Thinking About Tomorrow") as one axis. Distinct
% from net_stance_drift where motion cancels: churning tells gross
% motion apart from steady's none.
arcUp(U)   :- query(t), U = #count{ SS,T2,TT : shiftN(SS,T2,TT,up) }.
arcDown(D) :- query(t), D = #count{ SS,T2,TT : shiftN(SS,T2,TT,down) }.
feature(arc, escalating)   :- query(t), arcUp(U), arcDown(D), U > D.
feature(arc, deescalating) :- query(t), arcUp(U), arcDown(D), D > U.
feature(arc, churning)     :- query(t), arcUp(U), arcDown(D), U = D, U > 0.
feature(arc, steady)       :- query(t), arcUp(U), arcDown(D), U = D, U = 0.

%% ---- the world-reading ------------------------------------------------------

% [CONTESTED (parsimony)] which premise the telling rides, or none --
% spreading on it asks for one scenario per reading of the unobserved
feature(premise, A)    :- query(t), posit(A).
feature(premise, none) :- query(t), not somePosit.

%% ========================================================================
#show feature/2.
