%% focus: every scenario elects the question it answers.
%%
%% Classical scenario planning starts from a human-chosen focal issue
%% (Schwartz, Schoemaker) — but a chosen question is a prior: it
%% concentrates every future where someone is already looking, which is
%% tunnel vision. Since this project's goal is to take the human out of
%% the loop, the question here is not an input, it is PART OF THE
%% ANSWER:
%%
%%   - each story ELECTS exactly one askable dyad as its focal strand
%%     (askable = coupled in the opening state: alliance, border,
%%     trade, dependence, sanctions, channels, or a standing tension —
%%     questions are grounded in structure, not free-floating);
%%   - the aboutness disciplines bind against the elected strand: the
%%     story OPENS on it, TOUCHES it before it ends, and newcomers
%%     enter the cast only through opening-state couplings;
%%   - the election is #shown, so every model carries the question it
%%     answers — enumeration surfaces answers to questions nobody
%%     asked.
%%
%% An ask/2 fact (task.focal via the driver / --focal) pins the
%% election when an analyst does want a specific question.
%%
%% Requires scenario-core.lp and soundness.lp (acted, involves,
%% castBefore).

#program base.

#defined ask/2.
#show focal/2.

% opening-state couplings, symmetric closure
couplingRel("allied").  couplingRel("adjacent").    couplingRel("partners").
couplingRel("dependent"). couplingRel("sanctions"). couplingRel("talks").
couplingRel("tense").   couplingRel("hostile").     couplingRel("in_conflict").
couplingRel("aid").

coupled(A, B) :- initialState(variable((R, A, B)), value(variable((R, A, B)), true)),
                 couplingRel(R).
coupled(B, A) :- coupled(A, B).

% the questions worth asking: dyads the opening state couples
askable(A, B) :- coupled(A, B), A < B.
hasAskable :- askable(_, _).

% every story answers exactly one question, elected freely unless pinned
pinned :- ask(_, _).
focal(A, B) :- ask(A, B).
1 { focal(A, B) : askable(A, B) } 1 :- not pinned, hasAskable.

hasFocal :- focal(_, _).
focalCountry(A) :- focal(A, _).
focalCountry(B) :- focal(_, B).

#program step(t).

% 1. the story opens on its own question
focalOpening(t) :- involves(t, C), focalCountry(C).
:- t == 1, acted(t), hasFocal, not focalOpening(t).

% 2. the story touches its question before it ends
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
