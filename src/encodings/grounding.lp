%% grounding.lp — the opening state, derived from the raw news record.
%%
%% WHAT IT DOES: with a dumped dyad record (dyadStat/7 and friends,
%% from task.dyad_record — Goldstein sums scaled x100, everything
%% else raw counts), derives the DYNAMIC opening state the driver
%% used to compute in Python: the security-ladder level per pair,
%% open channels (talks), partnerships earned by a cooperative
%% verdict, popular discontent, war footings — and, on standing
%% wars, the aggressor of record: a curated warAggressor/2 fact
%% seeds the domain's (initiated ...) mark wherever the verdict
%% still reads in-conflict, so cameo-v15's condemn-aggression guard
%% protects the invaded side of wars that predate the window too.
%% All of it lands as initialState/2 atoms joining the compiled task
%% facts. The curated traits the event stream cannot see (borders,
%% alliances, standing sanctions, trade tables, economies,
%% populations) stay task facts, written by GdeltGrounder.ground.
%% The driver copies the derived opening state back into the UP task
%% after grounding (CAMEOScenarioGenerator._compile), so UP plan
%% validation and narration see the same world the solver starts
%% from.
%%
%% HOW: pure rules, no #script. Every share threshold is a rational
%% comparison over integer counts, cross-multiplied so no division
%% or float appears: q4/n >= .30 is 10*Q4 >= 3*N; mean Goldstein
%% <= -1.5 is G <= -150*N on the x100 sum. The old Python
%% classify()'s elif priority is the negation chain on the verdict
%% tiers. Derived heads are guarded by the compiled variable domain,
%% so war footings land on whichever mobilized arity the domain
%% version has (unary on v9-, directed on v10+).
%%
%% Status thresholds were calibrated on the week of 2026-06-23..07-06
%% (mean Goldstein / QuadClass-4 share, symmetric per pair):
%%   RUS-UKR -3.75/.42 and ISR-PSE -2.14/.35 -> in-conflict
%%   IND-PAK -1.34/.25                       -> hostile
%%   CHN-TWN +0.14 (q3 .22), RUS-USA +0.04   -> tense
%%   CAN-USA +1.87/.08                       -> cooperative
%%   CHN-USA +1.22/.10                       -> neutral
%%   POL-USA +0.08/.25 (wk of 07-09)         -> tense, NOT hostile:
%%                                              the q4 route needs
%%                                              non-positive tone
%%
%% REQUIRES: country/1 and popOf/2 from realism.lp; variable/1,
%% has/2 and the task-fact initialState/2 from the compiled task.
%% ENABLED BY: dyadStat/7 facts (task.dyad_record); inert without
%% them — a handwritten problem keeps its own opening state.

#program base.

#defined dyadStat/7.
#defined dyadStatLong/7.
#defined protests/2.
#defined actorEvents/2.
#defined minDyadEvents/1.
#defined warAggressor/2.
% the compiled variable domain enumerates only this domain version's
% fluent arities, so exactly one of the two mobilized patterns below
% can ever match a head
#defined variable/1.

hasDyadRecord :- dyadStat(_, _, _, _, _, _, _).

% every country pair, canonically ordered; the dump's orientation is
% whatever Python's sort said, so stats are read both ways
pair(A, B) :- country(A), country(B), A < B.
statPair(A, B, N, G, Q3, Q4, C) :- dyadStat(A, B, N, G, Q3, Q4, C).
statPair(B, A, N, G, Q3, Q4, C) :- dyadStat(A, B, N, G, Q3, Q4, C).
longPair(A, B, N, G, Q3, Q4, C) :- dyadStatLong(A, B, N, G, Q3, Q4, C).
longPair(B, A, N, G, Q3, Q4, C) :- dyadStatLong(A, B, N, G, Q3, Q4, C).

% one classifiable stats row per pair — (n, goldSum x100, q3, q4,
% consult) — the short window where thick enough (minDyadEvents),
% else the long re-read where the driver fetched one (the thin-dyad
% re-read stays a Python decision: it triggers downloads); a pair
% thin in both windows reads neutral below
stat(A, B, N, G, Q3, Q4, C) :- statPair(A, B, N, G, Q3, Q4, C),
                               pair(A, B), minDyadEvents(M), N >= M.
thin(A, B) :- statPair(A, B, N, _, _, _, _), pair(A, B),
              minDyadEvents(M), N < M.
thin(A, B) :- pair(A, B), hasDyadRecord,
              not statPair(A, B, _, _, _, _, _).
stat(A, B, N, G, Q3, Q4, C) :- thin(A, B), minDyadEvents(M), N >= M,
                               longPair(A, B, N, G, Q3, Q4, C).

% the classification ladder; a q4 burst on an otherwise positive dyad
% is a news artifact, not hostility (POL-USA above), so the q4 routes
% into in-conflict and hostile both need the tone to agree — tone
% alone still suffices for hostile
verdict(A, B, "in_conflict") :- stat(A, B, N, G, _, Q4, _),
                                10*Q4 >= 3*N, G <= -150*N.
verdict(A, B, "hostile") :- stat(A, B, N, G, _, _, _), G <= -50*N,
                            not verdict(A, B, "in_conflict").
verdict(A, B, "hostile") :- stat(A, B, N, G, _, Q4, _),
                            5*Q4 >= N, G <= 0,
                            not verdict(A, B, "in_conflict").
verdict(A, B, "tense") :- stat(A, B, N, G, _, _, _), G <= 75*N,
                          not verdict(A, B, "hostile"),
                          not verdict(A, B, "in_conflict").
verdict(A, B, "tense") :- stat(A, B, N, _, Q3, _, _), 50*Q3 >= 9*N,
                          not verdict(A, B, "hostile"),
                          not verdict(A, B, "in_conflict").
verdict(A, B, "cooperative") :- stat(A, B, N, G, _, Q4, _),
                                G >= 175*N, 10*Q4 < N,
                                not verdict(A, B, "tense"),
                                not verdict(A, B, "hostile"),
                                not verdict(A, B, "in_conflict").
settled(A, B) :- verdict(A, B, "in_conflict").
settled(A, B) :- verdict(A, B, "hostile").
settled(A, B) :- verdict(A, B, "tense").
settled(A, B) :- verdict(A, B, "cooperative").
verdict(A, B, "neutral") :- pair(A, B), hasDyadRecord,
                            not settled(A, B).

% the two-track split: a 'cooperative' verdict is a partnership
% signal, not a security level — it joins the curated trade table
% (task facts) on the partners tie and folds to neutral on the ladder
level(A, B, "neutral") :- verdict(A, B, "cooperative").
level(A, B, L)         :- verdict(A, B, L), L != "cooperative".
coopPartner(A, B) :- verdict(A, B, "cooperative").

% channels: only meaningful (and only read by the domain's
% de-escalation actions) on tense-or-worse dyads — consult share
% (CAMEO root 04) at least .20 of the pair's classified window
tenseOrWorse("tense"). tenseOrWorse("hostile"). tenseOrWorse("in_conflict").
talksTie(A, B) :- stat(A, B, N, _, _, _, C), 5*C >= N,
                  level(A, B, L), tenseOrWorse(L).

% discontent: protests (root 14) reach 8 per 1000 of the country's
% event volume, and never off fewer than 10 protest events
discontentPop(P, C) :- protests(C, Pr), actorEvents(C, E),
                       Pr >= 10, 1000*Pr >= 8*E, popOf(P, C).

% whoever is at war is on a war footing
warFooting(A, B) :- level(A, B, "in_conflict").
atWar(A) :- warFooting(A, _).
atWar(B) :- warFooting(_, B).

% the aggressor of record (curated, directed): a standing war
% carries no in-window attack to set (initiated ...), so the mark is
% seeded wherever the verdict still reads in-conflict — a war the
% window opens cooled seeds nothing. level/3 is canonical-ordered,
% the curated pair is not; read it both ways
aggressorOf(S, T) :- warAggressor(S, T), level(S, T, "in_conflict").
aggressorOf(S, T) :- warAggressor(S, T), level(T, S, "in_conflict").

% ...and the derived opening state itself, guarded by the compiled
% variable domain; symmetric relations are written both ways, war
% footings land on whichever mobilized arity this domain version has
open2(L, A, B)          :- level(A, B, L).
open2("talks", A, B)     :- talksTie(A, B).
open2("partners", A, B)  :- coopPartner(A, B).
open2("mobilized", A, B) :- warFooting(A, B).
initialState(variable((F, A, B)), value(variable((F, A, B)), true)) :-
    open2(F, A, B), variable(variable((F, A, B))).
initialState(variable((F, B, A)), value(variable((F, B, A)), true)) :-
    open2(F, A, B), variable(variable((F, B, A))).
initialState(variable(("mobilized", A)),
             value(variable(("mobilized", A)), true)) :-
    atWar(A), variable(variable(("mobilized", A))).
initialState(variable(("discontent", P, C)),
             value(variable(("discontent", P, C)), true)) :-
    discontentPop(P, C), variable(variable(("discontent", P, C))).
% the aggressor mark is the one DIRECTED thing this file derives —
% its own head, not open2's symmetric pair; the variable guard keeps
% it inert on domains without the fluent (cameo-v14 and older)
initialState(variable(("initiated", S, T)),
             value(variable(("initiated", S, T)), true)) :-
    aggressorOf(S, T), variable(variable(("initiated", S, T))).
