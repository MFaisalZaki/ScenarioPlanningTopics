% Beside polyscene's scenario engine (see check.py): a telling must use the
% action schema that `wanted/1` names.
#program base.
schema(N) :- actClass(_, N).
schema(N) :- action(action(N)).
#external wanted(N) : schema(N).

#program step(t).
used(N, t) :- occurs(A, t), actClass(A, N).
used(N, t) :- occurs(action(N), t), action(action(N)).
used(N, t) :- used(N, t-1), t > 1.

#program check(t).
:- query(t), wanted(N), not used(N, t).
