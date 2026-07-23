%% abduction.lp -- the premise-positing license.
%%
%% The engine owns the mechanism; the domain owns the menu
%% (candidatePremise) and its teeth (premiseDriver). At most one premise
%% may be posited; parsimony (the @0 minimize) doubles as the necessity
%% gate -- it sits above the ordinariness tiebreak (@-1) but below the
%% story tiers, so an idle premise is never stated and a premise-free
%% story that matches the story tiers always wins. A posited premise
%% must show in the telling at least premise_floor times.
%%
%% Reads the interface (candidatePremise, premiseDriver). Depends on
%% tuning.lp (premise_floor). posit/1 is #defined in interface.lp so a
%% topic that cites it stays quiet when this module is dropped.

%% ========================================================================
#program base.

% the abduction license: at most one premise from the domain's menu;
% parsimony doubling as the necessity gate -- above the ordinariness
% tiebreak, below the story tiers, so an idle premise is never stated
% and a premise-free story that matches the story tiers always wins
0 { posit(A) : candidatePremise(A) } 1.
#minimize { 1@0,A : posit(A) }.
#show assumption(A) : posit(A).

%% ========================================================================
#program step(t).

% coverage bookkeeping: the beats the premise directly licenses
% (gross, not net of the record)
carried(A,t) :- premiseDriver(_,_,A,t).

%% ========================================================================
#program check(t).

% the ad-hocness bar: the premise shows in the telling premise_floor
% times or more, or is not stated at all
:- query(t), posit(A), #count{ TT : carried(A,TT) } < premise_floor.
