%% stress profile: loose budgets, coverage-oriented; budgets still *measured*
%% so every scenario carries its audit trail.
#program base.
param(min_len, 4).
param(allow_unguarded, 1).   % reserved: no hard guards currently exist (audit: domain well-guarded)
budget(freq, 60).  budget(coher, 40).  budget(rational, 30).
budget(dynam, 30). budget(doctrine, 30).
