%% budget.lp -- the realism budget: the one reader of implausibility/4 (v4).
%%
%% THE PLAUSIBILITY GATE'S ADMITTING SIDE. The engine owns a single
%% budget constraint -- reified implausibility charges summed per
%% pool, query-gated, capped by the domain's declared poolCap;
%% families never trade off across pools. And the ordinariness
%% tiebreak at the very bottom of the objective stack (tier_polish):
%% among stories every tier above has tied, prefer the one that spends
%% the least implausibility. That tiebreak is this layer's ONE
%% preference -- the gate itself attaches no score.
%%
%% The canary: a family that fires outside every declared pool is a
%% silent hole in the domain's budget map -- its charges count toward
%% nothing but the tiebreak, so a story can tell that family for free.
%% unpooledFamily/1 shows the hole whenever the domain declares pools
%% at all, and `-c strict_pools=1` turns it into a hard error for CI.
%%
%% implausibility/4 is a shared bus with several writers (plausibility.lp
%% and the topic; more return with their layers) and exactly this one
%% reader. Its #defined declaration lives in interface.lp, not here.
%% Reads the interface (poolCap, inPool). Depends on tuning.lp
%% (tier_polish, polish_sign, stress, strict_pools).

%% ========================================================================
#program base.

#show implausibility/4.

%% ========================================================================
#program check(t).

% the ordinariness tiebreak, at the very bottom of the stack: among
% stories the tiers above have tied, prefer the one that spends the
% least implausibility. polish_sign (tuning.lp) is the wild-card
% switch: at -1 the same tiebreak prefers the MOST implausible telling
% the budgets admit -- the black-swan hunt -- and the tiers above
% stand untouched.
#minimize { W*polish_sign@tier_polish,F,R,TT : implausibility(F,R,TT,W) }.

% --- the budget schema ---------------------------------------------------
% one hard cap per pool the domain declares; families never trade off
% across pools. F rides in the tuple so pooling can never merge
% charges that were distinct within a family. stress (tuning.lp) is
% the leash: every declared cap is read at stress percent -- 100 (the
% default) is the domain's own budgets to the unit, 0 forbids pooled
% implausibility outright (the most conventional telling, or UNSAT --
% itself a finding), 300 is the wild-card sweep's triple leash.
:- query(t), poolCap(P,B,t),
   #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > (B*stress)/100.

% --- the canary ----------------------------------------------------------
% a family charged outside every pool, shown so a run wears the hole
% on its sleeve. Gated on the domain declaring pools at all, so a
% minimal topic with no budgets stays quiet.
unpooledFamily(F) :- query(t), implausibility(F,_,_,_), inPool(_,_),
                     not inPool(F,_).
#show unpooledFamily/1.
:- strict_pools = 1, unpooledFamily(_).
