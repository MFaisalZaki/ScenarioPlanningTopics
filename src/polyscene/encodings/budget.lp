%% budget.lp -- the realism budget: the one reader of implausibility/4.
%%
%% The engine owns a single budget constraint -- reified implausibility
%% charges summed per pool, query-gated, capped by the domain's declared
%% poolCap; families never trade off across pools. And the ordinariness
%% tiebreak at the very bottom of the objective stack (@-1): among
%% stories every tier above has tied, prefer the one that spends the
%% least implausibility.
%%
%% implausibility/4 is a shared bus with several writers (chain.lp,
%% realism.lp, and the topic) and exactly this one reader. Its #defined
%% declaration lives in interface.lp, not here. Reads the interface
%% (poolCap, inPool). No tuning constants of its own.

%% ========================================================================
#program base.

#show implausibility/4.

%% ========================================================================
#program check(t).

% the ordinariness tiebreak, at the very bottom of the stack -- below
% even premise parsimony at @0, so a premise can never be stated just
% to buy polish: among stories the tiers above have tied, prefer the
% one that spends the least implausibility
#minimize { W@-1,F,R,TT : implausibility(F,R,TT,W) }.

% --- the budget schema --------------------------------------------------------
% one hard cap per pool the domain declares; families never trade off
% across pools. F rides in the tuple so pooling can never merge
% charges that were distinct within a family.
:- query(t), poolCap(P,B,t),
   #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > B.
