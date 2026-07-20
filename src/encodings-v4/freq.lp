%% freq.lp -- the base-rate family: rarity priced from the record.
%%
%% An event class pays what its CAMEO root's observed volume over the
%% walked history says it should: the commonest root costs 1, every
%% halving of the record one more (rootRate/2, driver facts), plus
%% the within-root severity offset the root data cannot see (sev/2
%% -- a coup and a street protest are both root 14). The budget
%% scales with the telling: b_freq + 2 per beat-week, an 8-week
%% window admitting more eventfulness than a 3-week one. Unlisted
%% means "forgot", never "free".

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
% (observable/3). sev/2 adds the fine structure the root data cannot
% see: a coup and a street protest are both root 14, an occupation
% and a skirmish both root 19. Standalone runs without driver facts
% price every beat at the flat unlisted default instead.
#defined rootRate/2.
#defined observable/3.
#defined sev/2.          % driver facts, from the SEVERITY table
fwf(N, W+D) :- observable(N, R, _), rootRate(R, W), sev(N, D).
fwf(N, W)   :- observable(N, R, _), rootRate(R, W), not sev(N, _).

% the table is total over the live domain; an event class it does not
% place pays a default rate — unlisted means "forgot", never "free"
fwf_listed(N) :- fwf(N,_).

%% ========================================================================
#program step(t).

%% ---- freq: base rates --------------------------------------------------
implaus(freq, base_rate(N), t, W) :- beatname(N,t), fwf(N,W).
implaus(freq, unlisted(N),  t, 3) :- beatname(N,t), not fwf_listed(N).

%% ========================================================================
#program check(t).

:- query(t), #sum{ W,R,TT : implaus(freq,R,TT,W)     } > b_freq + 2*t.
