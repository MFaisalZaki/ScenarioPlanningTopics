%% driving-forces.lp -- driving forces, inherited from the scenario planning
%% literature (v4, NEW).
%%
%% The intuitive-logics school (Wack's Shell practice; Schwartz, "The
%% Art of the Long View"; van der Heijden, "Scenarios: The Art of
%% Strategic Conversation"; Schoemaker) generates scenarios by sorting
%% the driving forces behind a focal question along impact and
%% uncertainty. Only the two classes that survive that ranking shape
%% the scenario set, and both have exact logic-program counterparts:
%%
%%   HIGH IMPACT, LOW UNCERTAINTY -> PREDETERMINED ELEMENTS: forces
%%     already in motion that play out in EVERY scenario -- Wack's
%%     "rain that has already fallen in the mountains". Inherited here
%%     as hard conditions every telling must carry: a locked trend
%%     (trend/2) or an event already in the pipeline (inevitable/1,
%%     inevitableOn/3).
%%
%%   HIGH IMPACT, HIGH UNCERTAINTY -> CRITICAL UNCERTAINTIES: the axes
%%     on which the scenarios of a set DIFFER (the classic 2x2 scenario
%%     matrix crosses two of them). Resolving one uncertainty into one
%%     named outcome is MECHANICALLY a hard condition on the closing
%%     state -- the same constraint as v3's backcasting anchor, renamed
%%     to the literature (the scenario END STATE): one engine run per
%%     outcome (per cell of the matrix) generates the contrasting set.
%%
%% (Low-impact forces are the literature's background noise: dropped
%% from the exercise, so nothing here represents them.)
%%
%% Every instrument arrives as DATA: declared per run through the
%% facts channel (Topic.facts(), task.extra_facts), inert when absent.
%% All are CONSTRAINTS, so a mis-spelled declaration fails LOUD
%% (UNSAT) -- a hard constraint owes its author the loud failure --
%% and UNSAT itself is an answer: the world as modeled admits no
%% telling in which the declared certainties and the resolved
%% uncertainty coexist.
%%
%% Reads planner predicates (holds/3, numval/3) and reification
%% (eventName, told). Needs no consts.

#defined numval/3.        % the planner's numeric layer, absent in a
                          % boolean-only task

%% ========================================================================
#program check(t).

%% ---- predetermined elements ---------------------------------------------
% the locked trend: compiled numeric variable V closes strictly above
% (up) / below (down) its opening value. Met only when both endpoint
% reads exist and move the stated way, so a trend naming no numeric
% variable is UNSAT, the loud failure.
trendMet(V,up)   :- query(t), trend(V,up),   numval(V,X0,0), numval(V,X1,t), X1 > X0.
trendMet(V,down) :- query(t), trend(V,down), numval(V,X0,0), numval(V,X1,t), X1 < X0.
:- query(t), trend(V,D), not trendMet(V,D).

% the event in the pipeline: some beat of the named class is told
% somewhere in the window -- the WHEN stays the solver's to choose,
% which is what separates a predetermined element from a scripted one
classTold(C) :- query(t), inevitable(C), eventName(C,_).
:- query(t), inevitable(C), not classTold(C).

% ...and its directed form, on the principals' normal form (told/4):
% some C-class beat by S on T
pairTold(C,S,T) :- query(t), inevitableOn(C,S,T), told(C,S,T,_).
:- query(t), inevitableOn(C,S,T), not pairTold(C,S,T).

%% ---- critical uncertainties, resolved -----------------------------------
% boolean: the compiled variable V closes true / closes false. The
% closed world is read through `not holds(...true...)`, so an end state
% needs no explicit false atom to check against -- and an end state that
% names no compiled variable at all is UNSAT.
:- query(t), endState(V,true),  not holds(V, value(V,true), t).
:- query(t), endState(V,false),     holds(V, value(V,true), t).

% numeric: V closes at or above / at or below the stated level
endStateFloorMet(V,K) :- query(t), endStateAtLeast(V,K), numval(V,X,t), X >= K.
endStateCeilMet(V,K)  :- query(t), endStateAtMost(V,K),  numval(V,X,t), X <= K.
:- query(t), endStateAtLeast(V,K), not endStateFloorMet(V,K).
:- query(t), endStateAtMost(V,K),  not endStateCeilMet(V,K).
