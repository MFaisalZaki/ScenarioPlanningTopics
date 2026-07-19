%% dimensions.lp — the story's signature: reader-level features of
%% the told story, one atom per feature.
%%
%% WHAT IT DOES: derives feature(Kind, Payload) atoms — a uniform
%% arity-2 vocabulary, tuple payloads — naming what distinguishes
%% this story from another telling of the same window: the net
%% change-set (the report vocabulary re-read as signature atoms,
%% plus the arc projection — where each moved dyad ended and how far
%% it travelled — each country's ending posture, the focal country's
%% ending relation to every counterpart, and the dyadic
%% footprint), and the cast (who appears, who is
%% focal, how load-bearing each country is) with the ROLE each
%% country plays — aggressor, victim, broker, patron, defector,
%% occupier, liberator, embattled, reformer. Two stories that agree
%% on every feature atom are the same story with the furniture
%% moved; diversity machinery downstream compares these sets, never
%% the beat sequences.
%%
%% HOW: change-set features join report.lp's internal atoms
%% (shifted/gained/lost/domesticGained/domesticLost — not change/N,
%% which is pure output), so this file raises hasReport the way
%% shapes.lp does. Roles prefer the FLUENT WRITE where one names the
%% role (initiated -> aggressor/victim, aid -> patron, occupies ->
%% occupier, protesting -> embattled, reformed -> reformer): one
%% rule covers every sibling action that writes it, whatever the
%% arity, and stays inert on domains without the fluent. Where no
%% fluent records the role (broker, condemner, armorer, defector,
%% liberator — boolean-effect or effect-on-others actions) the rule
%% pattern-matches the occurs tuple, and its arity is pinned to the
%% compiled parameter count — those rules break silently if an
%% action gains a parameter; keep them in step with the domain.
%%
%% Payloads keep the compiled underscore spelling (they join against
%% internal atoms, and previous-run signatures fed back in as facts
%% should use it too). If the driver ever reads feature/2 back,
%% respell per-element on the way out the way change/N does (@pddl).
%%
%% REQUIRES: report.lp (shifted/gained/lost/domestic* internals);
%% shapes.lp (the rank/2 table); soundness.lp (involves/2); the base
%% encoding (occurs/caused/query); has/2 (typed objects); focal.lp's
%% focalCountry for the focal feature.
%% ENABLED BY: a storyDimensions fact; inert without it.

#program base.

#defined storyDimensions/0.
hasDimensions :- storyDimensions.

% the change-set features read the report vocabulary
hasReport :- hasDimensions.

% the mediate variants share an arity, so one rule brokers both
brokerName("mediate"). brokerName("mediate_conflict").

#show feature/2.

#program step(t).

% --- cast -------------------------------------------------------------

% a country is IN the cast the beat it first participates
% (involves/2 catches every parameter position; the type guard
% drops population groups)
cast(C) :- hasDimensions, involves(t, C), has(C, type("country")).
feature("cast", C) :- cast(C).

% --- roles: one rule per role -----------------------------------------

% aggressor — went on record: wrote (initiated C _) true; covers
% attack, strike and join-war in one rule (inert below cameo-v15)
role(C, "aggressor") :- hasDimensions,
    caused(variable(("initiated", C, T)),
           value(variable(("initiated", C, T)), true), t).

% victim — an aggressor went on record against it
role(C, "victim") :- hasDimensions,
    caused(variable(("initiated", S, C)),
           value(variable(("initiated", S, C)), true), t).

% broker — re-opened talks between third parties
role(M, "broker") :- hasDimensions, brokerName(N),
    occurs(action((N, M, _, _)), t).

% condemner — turned against a warring party unprompted
role(X, "condemner") :- hasDimensions,
    occurs(action(("condemn_aggression", X, _, _)), t).

% patron — opened the aid tap: wrote (aid C _) true; covers
% provide-aid and sustain-ally in one rule
role(C, "patron") :- hasDimensions,
    caused(variable(("aid", C, T)),
           value(variable(("aid", C, T)), true), t).

% armorer — put an ally on a war footing at its own expense
role(S, "armorer") :- hasDimensions,
    occurs(action(("arm_ally", S, _, _)), t).

% defector — walked out on one patron for a richer one
role(A, "defector") :- hasDimensions,
    occurs(action(("defect_to", A, _, _)), t).

% occupier — seized ground: wrote (occupies C _) true
role(C, "occupier") :- hasDimensions,
    caused(variable(("occupies", C, T)),
           value(variable(("occupies", C, T)), true), t).

% liberator — took its ground back by force
role(S, "liberator") :- hasDimensions,
    occurs(action(("liberate", S, _)), t).

% embattled — a government whose street rose during the window:
% wrote (protesting P C) true
role(C, "embattled") :- hasDimensions,
    caused(variable(("protesting", P, C)),
           value(variable(("protesting", P, C)), true), t).

% reformer — the window produced a reform (by concession or collapse)
role(C, "reformer") :- hasDimensions,
    caused(variable(("reformed", C)),
           value(variable(("reformed", C)), true), t).

feature("role", (C, R)) :- role(C, R).

#program check(t).

% --- the change-set: one feature per net change -----------------------
% (report.lp's internals are already net of reversals and guarded by
% query(t); the hasDimensions guard keeps the features opt-in even
% when the report is on for its own sake)

% each dyad's net ladder move
feature("shift", (A, B, From, To)) :- hasDimensions,
    shifted(A, B, From, To).

% a tie forged (partners, talks, allied; sanctions, aid, mobilized,
% occupies)
feature("gained", (R, A, B)) :- hasDimensions, gained(R, A, B).

% a tie cut
feature("lost", (R, A, B)) :- hasDimensions, lost(R, A, B).

% a street state the window created (discontent, protesting,
% repressed, uprising, reformed)
feature("dom-gained", (S, G)) :- hasDimensions, domesticGained(S, G).

% a street state the window cleared
feature("dom-lost", (S, G)) :- hasDimensions, domesticLost(S, G).

% --- the arc projection: the abstraction diversity keys on -----------

% each moved dyad's arc in ONE atom: where it ended, and how far it
% travelled, signed. The four readings this rule unifies are all
% recoverable from the payload — escalated is D > 0, settled is
% D < 0, a war opened is To = "in_conflict", a war closed is
% rank(To) - D = 3 (To and D pin From, so nothing the four atoms
% said is lost)
feature("arc", (A, B, To, D)) :- hasDimensions, shifted(A, B, From, To),
    rank(From, RF), rank(To, RT), D = RT - RF.

% the dyad was touched at all — the story's dyadic footprint
% (one helper, three readers: a shift or any tie movement)
dyadTouched(A, B) :- shifted(A, B, _, _).
dyadTouched(A, B) :- gained(_, A, B).
dyadTouched(A, B) :- lost(_, A, B).
feature("touched", (A, B)) :- hasDimensions, dyadTouched(A, B).

% --- the ending state, per COUNTRY ------------------------------------
% the arc atoms key on the pair, so "where does this country end up"
% is expressed nowhere on its own: two stories that leave alden at
% war — with different enemies — would share no ending-state atom.
% posture is the country-level projection: the highest rung each
% cast country ends on with ANYONE, read from either side of the
% canonical dyad (endLevel, report.lp)

% helper: the ladder read from either seat (endLevel stores each
% dyad once, A < B)
endsWith(C, D, L) :- hasDimensions, endLevel(C, D, L).
endsWith(D, C, L) :- hasDimensions, endLevel(C, D, L).

endRank(C, R) :- endsWith(C, D, L), rank(L, R).

feature("posture", (C, L)) :- query(t), hasDimensions, cast(C),
    P = #max{ R : endRank(C, R) }, rank(L, P).

% the focal country's ending RELATIONS: where the protagonist stands
% with every other country as the window closes — the board, seen
% from the focal seat. Unlike posture this is not cast-gated: an
% untouched neutral counterpart is part of the focal's profile
feature("focal-relation", (F, C, L)) :- query(t), hasDimensions,
    focalCountry(F), endsWith(F, C, L).

% --- cast aggregates, read once at the horizon ------------------------

% who the story is about
feature("focal", C) :- query(t), hasDimensions, focalCountry(C).

% how many countries the story needs
feature("cast-size", N) :- query(t), hasDimensions,
    N = #count{ C : cast(C) }.

% load-bearing vs one-beat cast: beats per country
feature("beats", (C, N)) :- query(t), hasDimensions, cast(C),
    N = #count{ T : involves(T, C) }.
