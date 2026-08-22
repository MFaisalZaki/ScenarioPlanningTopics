%% patterns.lp -- parametric charge templates, and the opt-in generic
%% families (v2, NEW).
%%
%% Three layers, all inert for a topic that declares nothing:
%%
%% 1. THE SEQUENCE TEMPLATE (afterCharge/7 + classIn/2). The commonest
%%    shape in a topic's own families is "a beat of kind A within K
%%    beats after a beat of kind B on the same pair reads staged":
%%    re-escalating right after de-escalating, breaking a fresh truce,
%%    punishing a concession just extracted, lurching past a
%%    capitulation. v1 topics wrote each as rules; v2 states each as
%%    ONE ROW of data. The class sets are open predicates -- fill them
%%    with facts, or with rules (e.g. every class at intensity >= 2).
%%
%% 2. THE COHERENCE PACK (enable(coherence)): generic charges about
%%    beats needing grounds -- yielding with no pressure to yield to,
%%    campaigning with no stake and no provocation, coercively
%%    demanding what the pair already settled.
%%
%% 3. THE DYNAMICS PACK (enable(dynamics)): generic charges about
%%    quarrels needing shapes -- a serious move the target never
%%    answers, and a pressure mark a settlement stepped over still
%%    standing at the close.
%%
%% Pack charges land in the engine families `coherence` and `dynamics`
%% -- a domain that enables a pack maps the family into a pool
%% (inPool) like any other; budget.lp's canary names it if forgotten.
%%
%% Reads the interface (directed, actionIntensity, yieldClass,
%% classIn, afterCharge, premiseLicensed) and world.lp (pressed,
%% campaign, settledSince, pairCalm, steppedOver, coerciveBeat,
%% warmBeat, maxIntensity, adversarialStake). Depends on tuning.lp
%% (w_yield, w_groundless, w_moot, w_dangling, w_dangling_late,
%% w_loaded_gun, serious_intensity).

%% ========================================================================
#program step(t).

%% ---- the sequence template ----------------------------------------------
% membership: the beat at t is a Set-class act by S on T
setBeat(Set,S,T,t) :- directed(C,S,T,t), classIn(Set,C).

% afterCharge(Family, Reason, SetA, SetB, Dir, K, W): a SetA beat by
% (S,T) within K beats after a SetB beat on the pair pays W. Dir
% orients the earlier beat: same = also by (S,T); rev = by (T,S);
% any = either direction.
implausibility(F, seq(R,S,T), t, W) :-
    afterCharge(F,R,SA,SB,same,K,W),
    setBeat(SA,S,T,t), setBeat(SB,S,T,TT), TT >= t-K, TT < t.
implausibility(F, seq(R,S,T), t, W) :-
    afterCharge(F,R,SA,SB,rev,K,W),
    setBeat(SA,S,T,t), setBeat(SB,T,S,TT), TT >= t-K, TT < t.
implausibility(F, seq(R,S,T), t, W) :-
    afterCharge(F,R,SA,SB,any,K,W),
    setBeat(SA,S,T,t), setBeat(SB,S,T,TT), TT >= t-K, TT < t.
implausibility(F, seq(R,S,T), t, W) :-
    afterCharge(F,R,SA,SB,any,K,W),
    setBeat(SA,S,T,t), setBeat(SB,T,S,TT), TT >= t-K, TT < t.

%% ---- the coherence pack -------------------------------------------------
% yielding needs a source of pressure: a yield-class beat with the
% actor under no live pressure from its target is theater
implausibility(coherence, unprovoked_yield(C,S,T), t, w_yield) :-
    enable(coherence), directed(C,S,T,t), yieldClass(C),
    not pressed(S,T,t).

% a campaign with no adversarial stake behind it and no provocation is
% theater -- unless a stated premise supplies the stake the record
% cannot see (premiseLicensed, the abduction hook)
implausibility(coherence, groundless_campaign(S,T), t, w_groundless) :-
    enable(coherence), campaign(S,T,t), not adversarialStake(S,T),
    not pressed(S,T,t), not premiseLicensed(S,T,t).

% demanding what you already have: the pair settled on stage, nothing
% since reopened the quarrel, and S opens a serious coercive move anyway
implausibility(coherence, moot_demand(C,S,T), t, w_moot) :-
    enable(coherence), directed(C,S,T,t), actionIntensity(C,L),
    L >= serious_intensity, settledSince(S,T,t).

%% ---- the dynamics pack: what answers a coercive move --------------------
% a serious move is answered once the target moves on the pair in a
% later beat, the pair settles, or -- below the ladder's top rung --
% the mover itself stands down
answered(S,T,TT) :- enable(dynamics), coerciveBeat(S,T,TT),
                    directed(_,T,S,t), TT < t.
answered(S,T,TT) :- enable(dynamics), coerciveBeat(S,T,TT),
                    pairCalm(S,T,t), TT < t.
answered(S,T,TT) :- enable(dynamics), directed(C,S,T,TT),
                    actionIntensity(C,L), L >= serious_intensity,
                    not maxIntensity(L), warmBeat(S,T,t), TT < t.

%% ========================================================================
#program check(t).

%% ---- the dynamics pack, judged whole ------------------------------------
% escalation that dangles: a serious coercive move the target never
% answers. The last two beats get a REDUCED rate (their answer may
% fall past the horizon).
implausibility(dynamics, dangling(C,S,T), TT, w_dangling) :-
    enable(dynamics), query(t), directed(C,S,T,TT),
    actionIntensity(C,L), L >= serious_intensity,
    not answered(S,T,TT), TT <= t-2.
implausibility(dynamics, dangling(C,S,T), TT, w_dangling_late) :-
    enable(dynamics), query(t), directed(C,S,T,TT),
    actionIntensity(C,L), L >= serious_intensity,
    not answered(S,T,TT), TT > t-2.

% the loaded gun: a pressure mark the pair's settlement stepped over,
% still physically standing when the story closes
implausibility(dynamics, loaded_gun(F,S,T), t, w_loaded_gun) :-
    enable(dynamics), query(t), steppedOver(F,S,T,t).
