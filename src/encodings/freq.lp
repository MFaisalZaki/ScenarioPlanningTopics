%% freq.lp -- realism family: how RARE is this kind of event?
%%
%% Every event class pays a cost based on how often its CAMEO root
%% appears in the observed record: the most common root costs 1, and
%% each halving of observed volume adds 1 (rootRate/2, driver facts).
%% severity/2 adds an offset within a root when the root is too
%% coarse (a coup and a street protest share root 14). An event
%% class missing from the tables pays a default of 3: unlisted means
%% "forgot", never "free".
%%
%% Budget: b_freq + 2 per step -- a longer story may contain more
%% rare events than a short one.

#const b_freq     = 6.   % base; the freq cap scales with the telling:
                         % b_freq + 2 per beat-week (an 8-week window
                         % admits more eventfulness than a 3-week one)

%% ========================================================================
#program base.

% frequency cost = base-rate rarity of the event class, derived from
% the record itself: the driver counts each CAMEO root's observed
% volume over the walked history and dumps rootRate(R, W) — the
% commonest root costs 1, every halving of the record costs one more,
% capped at 8 — joined per event class through the news-feed table
% (observable/3). severity/2 adds the fine structure the root data cannot
% see: a coup and a street protest are both root 14, an occupation
% and a skirmish both root 19. Standalone runs without driver facts
% price every beat at the flat unlisted default instead.
#defined rootRate/2.
#defined observable/3.
#defined severity/2.          % driver facts, from the SEVERITY table
rarityCost(N, W+D) :- observable(N, R, _), rootRate(R, W), severity(N, D).
rarityCost(N, W)   :- observable(N, R, _), rootRate(R, W), not severity(N, _).

% the table is total over the live domain; an event class it does not
% place pays a default rate — unlisted means "forgot", never "free"
rarityListed(N) :- rarityCost(N,_).

%% ========================================================================
#program step(t).

%% ---- freq: base rates --------------------------------------------------
implausibility(freq, base_rate(N), t, W) :- eventName(N,t), rarityCost(N,W).
implausibility(freq, unlisted(N),  t, 3) :- eventName(N,t), not rarityListed(N).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implausibility(freq,R,TT,W)     } > b_freq + 2*t.
