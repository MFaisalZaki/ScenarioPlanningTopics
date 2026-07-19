%% report.lp — where the world stands when the window closes.
%%
%% WHAT IT DOES: derives the story's NET changes against the opening
%% state, net of reversals, and #shows them as change/N atoms (first
%% argument: the kind) for the driver to read back as
%% Scenario.changes — already in the task's dash spelling, constant()
%% wrappers unwrapped (@pddl, soundness.lp), so the driver reads the
%% strings verbatim:
%%   change("shift", A, B, From, To)  each dyad's security-ladder move
%%   change("gained"|"lost", R, A, B) ties forged or cut — partners,
%%                    talks, allied (symmetric) and sanctions, aid,
%%                    mobilized, occupies (directed; mobilized is
%%                    dyadic on cameo-v10+, occupies on cameo-v14+)
%%   change("dom-gained"|"dom-lost", S, G)
%%                    per-country street states — discontent,
%%                    protesting, repressed, uprising, reformed
%%
%% ...and, beside the net changes, the story's unified interaction
%% trace, one atom per told inter-country beat:
%%   interaction(A, B, E, t)          country A did event class E to
%%                    country B at beat t — every country-to-country
%%                    interaction in one vocabulary (costPair
%%                    collapses the action arities, actionBase folds
%%                    compiled variants to the lifted name); domestic
%%                    beats score on (C, C) or a population group and
%%                    fall out of the country guards
%%
%% HOW: symmetric relations are maintained in both directions by
%% every action and initialised both ways, so one canonical reading
%% (A < B) is the whole story; directed ties keep their direction. A
%% story that settles early keeps its final state to the horizon by
%% inertia, so reading the end at query(t) is exact — and a change
%% made mid-story and undone by the end is no change. These are pure
%% derivation rules: requesting the report never changes which story
%% is optimal.
%%
%% REQUIRES: initialState/holds/query from the base encoding.
%% PROVIDES: the init*/end* vocabulary that focal.lp constrains and
%% shapes.lp reads.
%% ENABLED BY: hasReport — reportChanges (task.report_changes), a
%% focal question (focal.lp), or any shape (shapes.lp).

#program base.

#defined reportChanges/0.
hasReport :- reportChanges.

% the beat stride in days (driver-emitted, single source of truth):
% inert in rules — every price arrives already estimated at this
% stride — but shown, so dumps and models are self-describing
#defined beatDays/1.
#show beatDays/1.

% the dynamic dyadic vocabulary: the security ladder (exactly one
% level holds per dyad), the symmetric ties, and the directed ties
% (mobilized is directed on cameo-v10; on older unary domains no such
% dyadic variables exist and the entry is inert)
ladder("neutral"). ladder("tense"). ladder("hostile"). ladder("in_conflict").
symTie("partners"). symTie("talks").
symTie("allied").   % dynamic on cameo-v11; inert on older domains
dirTie("sanctions"). dirTie("aid"). dirTie("mobilized").
dirTie("occupies").  % dynamic on cameo-v14; inert on older domains

% where every dyad stands as the story opens
initLevel(A, B, L) :- hasReport, ladder(L), A < B,
    initialState(variable((L, A, B)), value(variable((L, A, B)), true)).
initTie(R, A, B)   :- hasReport, symTie(R), A < B,
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).
initTie(R, A, B)   :- hasReport, dirTie(R),
    initialState(variable((R, A, B)), value(variable((R, A, B)), true)).

% the domestic vocabulary: per-country street states (group-shaped
% except reformed), reported alongside the dyadic relations
domState("discontent"). domState("protesting"). domState("repressed").
domState("uprising").

initDomestic(S, G) :- hasReport, domState(S),
    initialState(variable((S, P, G)), value(variable((S, P, G)), true)).
initDomestic("reformed", G) :- hasReport,
    initialState(variable(("reformed", G)), value(variable(("reformed", G)), true)).

% the report, read off the model by the driver: every net change as
% one change/N atom whose first argument is its kind
#show change/5.
#show change/4.
#show change/3.
#show interaction/4.

#program step(t).

% the unified interaction trace: at beat t, country A did event class
% E to country B — costPair (realism.lp) collapses every action arity
% to the scored pair, the country guards drop the domestic beats, and
% the head respells to the task's dashes like change/N (pure output,
% nothing joins on it)
interaction(@pddl(A), @pddl(B), @pddl(E), t) :- hasReport,
    costPair(t, A, B), country(A), country(B), A != B,
    eventName(t, N), actionBase(N, E).

#program check(t).

% ...and where every dyad stands when the window closes
endLevel(A, B, L) :- query(t), hasReport, ladder(L), A < B,
    holds(variable((L, A, B)), value(variable((L, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasReport, symTie(R), A < B,
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).
endTie(R, A, B)   :- query(t), hasReport, dirTie(R),
    holds(variable((R, A, B)), value(variable((R, A, B)), true), t).

% the net changes: each dyad's ladder shift over the story, and the
% ties it forged or cut
shifted(A, B, From, To) :- initLevel(A, B, From), endLevel(A, B, To),
                           From != To.
gained(R, A, B) :- endTie(R, A, B), not initTie(R, A, B).
lost(R, A, B)   :- query(t), hasReport, initTie(R, A, B),
                   not endTie(R, A, B).

% ...and where the street stands, per country
endDomestic(S, G) :- query(t), hasReport, domState(S),
    holds(variable((S, P, G)), value(variable((S, P, G)), true), t).
endDomestic("reformed", G) :- query(t), hasReport,
    holds(variable(("reformed", G)), value(variable(("reformed", G)), true), t).
domesticGained(S, G) :- endDomestic(S, G), not initDomestic(S, G).
domesticLost(S, G)   :- query(t), initDomestic(S, G),
                        not endDomestic(S, G).

% the report, in one shown vocabulary — respelled to the task's
% dashes on the way out (@pddl, soundness.lp): change/N is pure
% output, nothing joins on it, so the heads convert directly
change("shift", @pddl(A), @pddl(B), @pddl(From), @pddl(To))
                                  :- shifted(A, B, From, To).
change("gained", @pddl(R), @pddl(A), @pddl(B)) :- gained(R, A, B).
change("lost", @pddl(R), @pddl(A), @pddl(B))   :- lost(R, A, B).
change("dom-gained", @pddl(S), @pddl(G)) :- domesticGained(S, G).
change("dom-lost", @pddl(S), @pddl(G))   :- domesticLost(S, G).
