%% =====================================================================
%% tempo.lp — calendar constraints (Level 2 temporal information).
%% =====================================================================
%%
%% THE IDEA. The planning encoding is timeless: a step is the next
%% newsworthy beat, and the tempo layer (src/tempo.py) stamps calendar
%% windows on finished plans from per-event latency priors. That is
%% enough to NARRATE time, but not to CONSTRAIN it — "a fresh war within
%% 30 days" is a different question from "a fresh war in ten beats", and
%% answering it prunes classes: a story whose beats cannot physically
%% fit inside the deadline is not a future of the constrained space.
%%
%% HOW FEASIBILITY IS DECIDED (the load-bearing trick). Each step's
%% duration ranges over its prior band [Lo, Hi], and every supported
%% calendar constraint is an UPPER bound on a prefix of the story
%% (event family within Max days; whole story within spanMax). For pure
%% upper bounds, a calendar exists iff the ALL-LO calendar satisfies
%% them — prefix sums are minimized coordinate-wise by taking every
%% step at its lo bound. So no per-step duration choice is grounded at
%% all: minDay/2 below is a deterministic function of the action
%% sequence, and the constraints add zero nondeterminism to the search.
%% (A first version grounded a spans(T, D) choice rule; it multiplied
%% every SAT check by the calendar space for no semantic gain. If
%% two-sided windows ever arrive — "war between day 20 and 40" AND a
%% second coupled window — the choice encoding is the upgrade path;
%% one-sided lower bounds would only need the dual all-HI maxDay/2.)
%%
%% The most plausible CALENDAR of a surviving plan (closest to the
%% typical priors under the same caps) is computed exactly by the
%% driver in Python (tempo.fit) and stamped as plan.tempo_spans — the
%% solver decides which stories survive, Python dates the survivors.
%%
%% Timing never splits classes (nothing here is #projected — there is
%% nothing to project) and never prices tellings (no objective, so the
%% cost vector stays strategic-only and the tier machinery is
%% untouched). With no constraint active the class space is exactly
%% what it is without this file.
%%
%% LOADED ONLY IN TEMPORAL MODE: the driver adds this file (plus the
%% injected facts below) when constructed with deadlines / span_max /
%% temporal=True; default runs never ground it.
%%
%% DRIVER-INJECTED VOCABULARY:
%%   tempoPrior(Base, Lo, Typ, Hi) — per-event latency prior in days,
%%       generated from tempo.py's TYPICAL_DAYS (one source of truth;
%%       compiled underscore spelling);
%%   tempoDefault(Lo, Typ, Hi)     — fallback for unlisted actions;
%%   deadlineBy(Id, Max) + deadlineEvent(Id, Base)
%%       — temporal stratum: some event of family Id (any listed Base)
%%         must land within Max days of the horizon opening ("war within
%%         30 days" lists attack/strike/join_war under one Id);
%%   spanMax (constant, -c spanMax=N) — hard cap on the whole story's
%%       calendar; 0 disables.

%% ---- the base event of each step ---------------------------------------
%% Same arity fan and baseOf folding as signature.lp's matchers: the
%% or-branch variants of an action share one tempo prior.

stepBase(T, B) :- occurs(action((N, _)), T),          baseOf(N, B).
stepBase(T, B) :- occurs(action((N, _, _)), T),       baseOf(N, B).
stepBase(T, B) :- occurs(action((N, _, _, _)), T),    baseOf(N, B).
stepBase(T, B) :- occurs(action((N, _, _, _, _)), T), baseOf(N, B).

%% ---- each step's fastest credible arrival --------------------------------
stepLo(T, Lo) :- stepBase(T, B), tempoPrior(B, Lo, _, _).
stepLo(T, Lo) :- stepBase(T, B), not tempoPrior(B, _, _, _),
                 tempoDefault(Lo, _, _).

%% minDay(T, S): step T cannot land sooner than S days into the story.
minDay(T, S) :- time(T), T > 0,
                S = #sum { Lo, T2 : stepLo(T2, Lo), time(T2), T2 <= T }.

%% ---- hard calendar constraints -------------------------------------------
%% The whole story must fit inside spanMax days (0 = no cap).
:- spanMax != 0, minDay(horizon, S), S > spanMax.

%% Temporal strata: some event of the family must be able to land
%% inside the deadline. A class none of whose tellings can make the
%% date is pruned from the space — that is the point.
deadlineMet(Id) :- deadlineBy(Id, Max), deadlineEvent(Id, B),
                   stepBase(T, B), minDay(T, S), S <= Max.
:- deadlineBy(Id, _), not deadlineMet(Id).

#defined tempoPrior/4.
#defined tempoDefault/3.
#defined deadlineBy/2.
#defined deadlineEvent/2.
