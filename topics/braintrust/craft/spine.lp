%% spine.lp -- the story spine, the closing law, and the resolution.
%%
%% Kenn Adams' story spine ("How to Improvise a Full-Length Play"; at
%% Pixar via Coats' rule 4): "Once upon a time there was ___. Every
%% day, ___. One day ___. Because of that, ___. Because of that, ___.
%% Until finally ___." Half of it the engine already enforces and this
%% file only NAMES: "because of that" is the causal chain (chain.lp,
%% whose episodic charge cites Poetics IX by name, and roles.lp, which
%% pays for depth at @4). What was missing is the rest of the sentence:
%% that a telling opens on an equilibrium, that one beat BREAKS it,
%% that the break comes early, and that "until finally" actually
%% arrives -- the closing law, which is winedark's fateNeed design
%% lifted into the pack (and Coats' rule 7, endings before middles:
%% the endings are authored first, as terminal lines, and the solve
%% works back from them).
%%
%% Everything here is guarded on the story-bible vocabulary that gives
%% it meaning: no routine/1, no equilibrium to speak of and no spine
%% charge; no endingNeed/2, no closing law. Read-outs (beatRole) cost
%% nothing and derive wherever a telling exists at all.

%% ========================================================================
#program base.

featureAxis(ending).
featureAxis(resolution).

endingLine(E)   :- endingNeed(E, _).
routineDeclared :- routine(_).
wantDeclared    :- want(_).
needDeclared    :- need(_).

#show beatRole/2.
#show incidentAt/1.
#show endingClosed/2.
#show freshClose/2.
#show resolution/1.

%% ========================================================================
% whether each terminal line stands in each STATE (0 is the opening
% board): the closing law below reads the horizon state, and the
% fresh-close law reads the state the last beat found
lineMissedAt(E, 0) :- endingNeed(E, X), not holds(X, value(X, true), 0).
lineDoneAt(E, 0)   :- endingLine(E), not lineMissedAt(E, 0).

%% ========================================================================
#program step(t).

% "Every day": a routine beat maintains the equilibrium; any other
% told beat can break it, and the first that does is "One day"
routineBeat(t) :- eventName(N, t), routine(N).
breakBeat(t)   :- acted(t), not routineBeat(t).

lineMissedAt(E, t) :- endingNeed(E, X), not holds(X, value(X, true), t).
lineDoneAt(E, t)   :- endingLine(E), not lineMissedAt(E, t).

%% ========================================================================
#program check(t).

% --- until finally: every telling must CLOSE -----------------------------
% A telling that reaches its horizon short of every terminal line is
% not a story, it is a story cut off. Guarded on endingLine, so a
% world declaring no endings keeps solving. (Lifted verbatim from the
% winedark topic, where the design first demanded it.)
endingMissed(E, t) :- query(t), endingNeed(E, X), not holds(X, value(X, true), t).
endingClosed(E, t) :- query(t), endingLine(E), not endingMissed(E, t).
anyEnding(t)       :- endingClosed(_, t).
feature(ending, E) :- endingClosed(E, t).
:- query(t), endingLine(_), not anyEnding(t).

% ...and "until finally" means FINALLY: the telling's last beat is the
% one that completes a line it closes on. Without this the objectives
% happily pad beats past the ending — the story outliving its close,
% which Poetics VIII already forbids: a part whose presence or absence
% makes no difference is no part of the whole. (A world whose opening
% board already satisfies a line can never close it freshly — declare
% lines the telling has to REACH.)
freshClose(E, TC) :- query(t), endingClosed(E, t), closingAt(TC),
                     not lineDoneAt(E, TC-1).
:- query(t), anyEnding(t), closingAt(TC), not freshClose(_, TC).

% --- the beats, phased ---------------------------------------------------
% (bound through the domain predicate before the aggregate test, so an
% empty set grounds no candidate instead of an #inf one)
incidentAt(TI) :- query(t), breakBeat(TI), TI = #min{ TT : breakBeat(TT) }.
closingAt(TC)  :- query(t), acted(TC),     TC = #max{ TT : acted(TT) }.

beatRole(TT, once_upon_a_time) :- acted(TT), incidentAt(TI), TT < TI.
beatRole(TI, one_day)          :- incidentAt(TI).
beatRole(TT, because_of_that)  :- acted(TT), incidentAt(TI), closingAt(TC),
                                  TT > TI, TT < TC, grounded(TT).
beatRole(TT, and_then)         :- acted(TT), incidentAt(TI), closingAt(TC),
                                  TT > TI, TT < TC, not grounded(TT).
beatRole(TC, until_finally)    :- closingAt(TC), incidentAt(TI), TC > TI.

% --- the incident's place ------------------------------------------------
% Both charges need routine/1 to mean anything: with no "every day"
% vocabulary there is no equilibrium to open on or to overstay.
%
% A cold open pays a little: the first beat is already the break, and
% the audience never saw the life it broke.
implausibility(spine, cold_open, TI, w_cold_open) :-
    routineDeclared, incidentAt(TI), firstBeat(TI).

% ...and a late one pays more: the incident should land in the first
% third (spine_opening_div) of the TOLD length -- one charge for the
% incident itself, and one per EVERY-DAY BEAT loitering past the
% window ("Once upon a time" and "Every day" are two sentences in
% Adams' spine, not an act): per beat, because the engine's breadth
% and depth objectives will otherwise happily open on six bus rides,
% and a single flat charge loses that argument.
implausibility(spine, late_incident, TI, w_late_incident) :-
    routineDeclared, incidentAt(TI), closingAt(TL),
    TI > (TL + spine_opening_div - 1) / spine_opening_div.
implausibility(spine, slow_open(TT), TT, w_late_incident) :-
    routineDeclared, incidentAt(TI), closingAt(TL), acted(TT), TT < TI,
    TT > (TL + spine_opening_div - 1) / spine_opening_div.

% --- the detour cap ------------------------------------------------------
% "Simplify. Focus. ... Hop over detours" (Coats 5). The engine's depth
% objective will happily pad a telling with routine beats that chain on
% each other's marks; craft says the everyday material must not
% OUTNUMBER the story. Charged per routine beat whenever routine beats
% exceed half the telling -- per beat, so the craft budget actually
% bites on long detours instead of pricing a ten-beat wander like a
% one-beat one.
routineTold(TT)  :- acted(TT), routineBeat(TT).
routineCount(RN) :- query(t), RN = #count{ TT : routineTold(TT) }.
toldCount(N)     :- query(t), N = #count{ TT : acted(TT) }.
implausibility(spine, filler(TT), TT, w_filler) :-
    query(t), routineDeclared, routineTold(TT),
    routineCount(RN), toldCount(N), 2*RN > N.

% --- the resolution: what the ending is worth ----------------------------
% The want/need quadrant (Movshovitz): the external prize against the
% internal truth. Pixar's signature close is bittersweet -- the need
% won, the want surrendered -- but no quadrant is preferred here: the
% axis exists to be SPREAD on, one telling per reachable quadrant, and
% askResolution/1 to be pinned when a run wants one flavour.
wantMissed :- query(t), want(V), not holds(V, value(V, true), t).
needMissed :- query(t), need(V), not holds(V, value(V, true), t).
gotWant    :- query(t), wantDeclared, not wantMissed.
gotNeed    :- query(t), needDeclared, not needMissed.

resolution(sweet)       :- gotWant, gotNeed.
resolution(bittersweet) :- gotNeed, wantDeclared, not gotWant.
resolution(hollow)      :- gotWant, needDeclared, not gotNeed.
resolution(tragic)      :- query(t), wantDeclared, needDeclared,
                           not gotWant, not gotNeed.
feature(resolution, R)  :- resolution(R).

:- query(t), askResolution(R), not resolution(R).
