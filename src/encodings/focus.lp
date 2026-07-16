%% focus: a scenario answers a focal question.
%%
%% Scenario planning's first step (Schwartz, Schoemaker) is choosing the
%% focal issue — scenarios are futures OF something, not world
%% simulations. The driver passes the focal dyad as a fact:
%%
%%   focal(constant("russia"), constant("ukraine")).
%%
%% via extra_facts (see GdeltGrounder task.dyad_statuses for picking
%% one). Without a focal fact this file is inert.
%%
%% Disciplines:
%%   1. the story OPENS on the focal strand: the first event involves a
%%      focal country;
%%   2. the story TOUCHES the focal dyad: at least one event involves
%%      both focal countries — a story that never visits its own
%%      question is about something else;
%%   3. GATED ENTRY: a country joins the cast only if the opening state
%%      couples it to someone already in the story (alliance, border,
%%      trade, dependence, sanctions, channels, or a standing tension)
%%      — nobody wanders in from nowhere.
%%
%% Requires scenario-core.lp and soundness.lp (acted, involves,
%% castBefore).

#program base.

#defined focal/2.

hasFocal :- focal(_, _).
focalCountry(A) :- focal(A, _).
focalCountry(B) :- focal(_, B).

% opening-state couplings, symmetric closure
couplingRel("allied").  couplingRel("adjacent").    couplingRel("partners").
couplingRel("dependent"). couplingRel("sanctions"). couplingRel("talks").
couplingRel("tense").   couplingRel("hostile").     couplingRel("in_conflict").
couplingRel("aid").

coupled(A, B) :- initialState(variable((R, A, B)), value(variable((R, A, B)), true)),
                 couplingRel(R).
coupled(B, A) :- coupled(A, B).

#program step(t).

% 1. the story opens on the focal strand
focalOpening(t) :- involves(t, C), focalCountry(C).
:- t == 1, acted(t), hasFocal, not focalOpening(t).

% 2. the story touches the focal dyad before it ends
touchedFocalBy(t) :- involves(t, A), involves(t, B), focal(A, B).
touchedFocalBy(t) :- touchedFocalBy(t-1).
:- stopped(t), acted(t-1), hasFocal, not touchedFocalBy(t-1).

% 3. gated entry: newcomers must be coupled to the cast
enters(C, t) :- involves(t, C), not castBefore(C, t), has(C, type("country")).
:- acted(t), t > 1, hasFocal, enters(C, t),
   not coupledToCast(C, t).
coupledToCast(C, t) :- enters(C, t), coupled(C, D), castBefore(D, t).

#program check(t).

% a story that runs to the horizon must also have touched its question
:- query(t), acted(t), hasFocal, not touchedFocalBy(t).
