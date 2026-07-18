%% utility.lp — rational actors: interests price the telling.
%%
%% WHAT IT DOES: gives every country a utility — an analyst-provided
%% weighted sum over what the world state says about it — and
%% penalizes IRRATIONALITY: a beat that leaves its own initiator
%% worse off counts against the story in proportion to the loss. The
%% realism envelope says what the news could support; utility says
%% what makes sense for the one doing it — a convincing narrative is
%% both. Self-harm is penalized, never forbidden (nations do act
%% against interest); the rival_economy feature is what lets coercion
%% be rational — hurting a hostile rival's economy counts FOR the
%% actor, so sanctions and war can pay their way when the analyst's
%% weights say the rivalry is worth it.
%%
%% HOW: utilAt(C, t, U) sums the weighted features over holds at t
%% (duplicated for t = 0, the opening state, like shapes.lp's
%% tracking); the initiator of each beat is its first parameter — the
%% same convention the news scoring uses, so population groups
%% "initiate" protests and domestic eruptions go unpenalized here.
%% The penalty is minimized at priority 0, the bottom of the stack —
%% below breadth (focal.lp, priority 2) and the tightest-telling
%% beat minimum (pacing.lp, priority 1): the widest admissible week,
%% in the fewest beats, at the most rational telling. The
%% end-of-story ledger (utilityShift/2, #shown) reports who won and
%% lost the week.
%%
%% FEATURES (weights per country — the pooled default enters as
%% defaultWeight/2, per-country overrides as countryWeight/3, dumped
%% from the utilities weights JSON; the merge happens here):
%%   economy        per point of the economy fluent
%%   partners / allied            per standing tie
%%   tense_dyad / hostile_dyad / war_dyad   per dyad at that level
%%   sanctioned     per sanctions regime on the country
%%   threatened     per force posture aimed at it (cameo-v10+)
%%   unrest         per active street state (discontent, protesting,
%%                  uprising — deeper unrest counts more states)
%%   rival_economy  per point of a hostile-or-worse rival's economy
%%                  (weight it NEGATIVE: the rival's strength is your
%%                  loss, so grinding it down is your gain)
%%
%% REQUIRES: costPair from realism.lp; holds/numval/has from the
%% base encoding and task facts.
%% ENABLED BY: defaultWeight/2 / countryWeight/3 facts
%% (ground(utilities=FILE)); inert without them.

#program base.

#defined defaultWeight/2.
#defined countryWeight/3.

% each country's profile: its own weights where given, the pooled
% default for the rest
utilityWeight(C, F, W) :- countryWeight(C, F, W).
utilityWeight(C, F, W) :- has(C, type("country")), defaultWeight(F, W),
                          not countryWeight(C, F, _).
hasUtility :- utilityWeight(_, _, _).

% a weight must name a feature the encoding computes — a typo'd
% feature admits no story at all rather than silently pricing nothing
knownFeature("economy"). knownFeature("partners"). knownFeature("allied").
knownFeature("tense_dyad"). knownFeature("hostile_dyad").
knownFeature("war_dyad"). knownFeature("sanctioned").
knownFeature("threatened"). knownFeature("unrest").
knownFeature("rival_economy").
:- utilityWeight(_, F, _), not knownFeature(F).

% the unrest states a government answers for
unrestState("discontent"). unrestState("protesting"). unrestState("uprising").

% hostile-or-worse: the rivals whose strength counts against you
rivalAt(C, B, 0) :- hasUtility,
    holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), 0).
rivalAt(C, B, 0) :- hasUtility,
    holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), 0).

% a country's utility of the opening state
utilAt(C, 0, U) :- hasUtility, has(C, type("country")),
    U = #sum {
        W * X, "economy" :
            utilityWeight(C, "economy", W),
            numval(variable(("economy", C)), X, 0);
        W, "partners", B :
            utilityWeight(C, "partners", W),
            holds(variable(("partners", C, B)), value(variable(("partners", C, B)), true), 0);
        W, "allied", B :
            utilityWeight(C, "allied", W),
            holds(variable(("allied", C, B)), value(variable(("allied", C, B)), true), 0);
        W, "tense", B :
            utilityWeight(C, "tense_dyad", W),
            holds(variable(("tense", C, B)), value(variable(("tense", C, B)), true), 0);
        W, "hostile", B :
            utilityWeight(C, "hostile_dyad", W),
            holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), 0);
        W, "war", B :
            utilityWeight(C, "war_dyad", W),
            holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), 0);
        W, "sanctioned", B :
            utilityWeight(C, "sanctioned", W),
            holds(variable(("sanctions", B, C)), value(variable(("sanctions", B, C)), true), 0);
        W, "threatened", B :
            utilityWeight(C, "threatened", W),
            holds(variable(("mobilized", B, C)), value(variable(("mobilized", B, C)), true), 0);
        W, "unrest", S :
            utilityWeight(C, "unrest", W), unrestState(S),
            holds(variable((S, P, C)), value(variable((S, P, C)), true), 0);
        W * X, "rival", B :
            utilityWeight(C, "rival_economy", W), rivalAt(C, B, 0),
            numval(variable(("economy", B)), X, 0)
    }.

#program step(t).

rivalAt(C, B, t) :- hasUtility,
    holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), t).
rivalAt(C, B, t) :- hasUtility,
    holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), t).

% ...and of every beat's state (the same sum, one beat later)
utilAt(C, t, U) :- hasUtility, has(C, type("country")),
    U = #sum {
        W * X, "economy" :
            utilityWeight(C, "economy", W),
            numval(variable(("economy", C)), X, t);
        W, "partners", B :
            utilityWeight(C, "partners", W),
            holds(variable(("partners", C, B)), value(variable(("partners", C, B)), true), t);
        W, "allied", B :
            utilityWeight(C, "allied", W),
            holds(variable(("allied", C, B)), value(variable(("allied", C, B)), true), t);
        W, "tense", B :
            utilityWeight(C, "tense_dyad", W),
            holds(variable(("tense", C, B)), value(variable(("tense", C, B)), true), t);
        W, "hostile", B :
            utilityWeight(C, "hostile_dyad", W),
            holds(variable(("hostile", C, B)), value(variable(("hostile", C, B)), true), t);
        W, "war", B :
            utilityWeight(C, "war_dyad", W),
            holds(variable(("in_conflict", C, B)), value(variable(("in_conflict", C, B)), true), t);
        W, "sanctioned", B :
            utilityWeight(C, "sanctioned", W),
            holds(variable(("sanctions", B, C)), value(variable(("sanctions", B, C)), true), t);
        W, "threatened", B :
            utilityWeight(C, "threatened", W),
            holds(variable(("mobilized", B, C)), value(variable(("mobilized", B, C)), true), t);
        W, "unrest", S :
            utilityWeight(C, "unrest", W), unrestState(S),
            holds(variable((S, P, C)), value(variable((S, P, C)), true), t);
        W * X, "rival", B :
            utilityWeight(C, "rival_economy", W), rivalAt(C, B, t),
            numval(variable(("economy", B)), X, t)
    }.

% the initiator of each beat, by the same first-parameter convention
% the news pricing uses (population groups initiate protests, so
% domestic eruptions carry no rationality price)
actorOf(t, C) :- costPair(t, C, _), has(C, type("country")).

% a beat that leaves its own initiator worse off is surprising in
% proportion to the loss — priced, not forbidden
irrational(t, D) :- actorOf(t, C), utilAt(C, t-1, U0), utilAt(C, t, U1),
                    D = U0 - U1, D > 0.

#minimize { D, t, "irrationality" : irrational(t, D) }.

#program check(t).

% the ledger: who won and lost the week, read off by the driver —
% shown in the task's dash spelling (@pddl, soundness.lp)
utilityShift(C, D) :- query(t), hasUtility, utilAt(C, 0, U0),
                      utilAt(C, t, U1), D = U1 - U0, D != 0.
#show utilityShift(@pddl(C), D) : utilityShift(C, D).
