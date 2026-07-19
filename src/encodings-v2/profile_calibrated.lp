%% calibrated profile: tight band on all families; the driver then reweights
%% the pool by exp(-lambda * cost) so ensemble frequencies track the declared
%% quasi-likelihoods rather than solver enumeration order.
#program base.
param(min_len, 3).
budget(freq, 14).  budget(coher, 6).  budget(rational, 6).
budget(dynam, 8).  budget(doctrine, 8).
