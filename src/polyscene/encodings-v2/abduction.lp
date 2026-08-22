%% abduction.lp -- the premise-positing license (v2).
%%
%% The engine owns the mechanism; the domain owns the menu
%% (candidatePremise) and its teeth (premiseDriver). At most
%% premise_max premises may be posited (default 1, the v1 behavior);
%% parsimony (the tier_parsimony minimize) doubles as the necessity
%% gate -- it sits above the ordinariness tiebreak but below the story
%% tiers, so an idle premise is never stated and a premise-free story
%% that matches the story tiers always wins. A posited premise must
%% show in the telling at least premise_floor times.
%%
%% NEW in v2: the engine routes premiseDriver into the motivation
%% machinery itself -- driven/3 (silencing the conciliation gate) and
%% the drivenBy ledger -- which v1 topics wired by hand. Rebuttal (the
%% story must not contradict its premise) stays in the domain as
%% integrity constraints over its own projections, as does the
%% premiseLicensed waiver the coherence pack reads.
%%
%% Reads the interface (candidatePremise, premiseDriver). Depends on
%% tuning.lp (premise_floor, premise_max, tier_parsimony). posit/1 is
%% #defined in interface.lp so a topic that cites it stays quiet when
%% this module is dropped.

%% ========================================================================
#program base.

% the abduction license: at most premise_max premises from the
% domain's menu; parsimony doubling as the necessity gate
0 { posit(A) : candidatePremise(A) } premise_max.
#minimize { 1@tier_parsimony,A : posit(A) }.
#show assumption(A) : posit(A).

%% ========================================================================
#program step(t).

% coverage bookkeeping: the beats the premise directly licenses
% (gross, not net of the record)
carried(A,t) :- premiseDriver(_,_,A,t).

% a posited premise is a driver like any other: it silences the
% conciliation gate on the beats it licenses and signs the ledger.
% (driven/3 atoms on beats the gate never prices are harmless; the
% chain edge, if the premise cites a told beat, is the domain's to
% add -- a premise itself is not an event in the telling.)
driven(S,T,t) :- premiseDriver(S,T,_,t).
drivenBy(t,A) :- premiseDriver(_,_,A,t).

%% ========================================================================
#program check(t).

% the ad-hocness bar: the premise shows in the telling premise_floor
% times or more, or is not stated at all
:- query(t), posit(A), #count{ TT : carried(A,TT) } < premise_floor.
