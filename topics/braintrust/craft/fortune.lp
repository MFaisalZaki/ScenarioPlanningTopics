%% fortune.lp -- the hero's fortune, read as a track: rises, falls,
%% reversals, the climax and its place.
%%
%% Aristotle again, and the craft that repeats him: a complex plot
%% turns -- peripeteia, "a change of the actions to their opposite"
%% (Poetics XI), and the simple plot without one is the lesser kind
%% (X). Coats' rule 16 asks the same question forward: what are the
%% stakes, what happens if the hero fails, stack the odds -- a story
%% where nothing ever goes wrong has no odds to stack.
%%
%% The track costs a world NOTHING to unlock: it is derived from the
%% motive/3 stakes the topic already declares for the engine's @2
%% objective. A beat that flips a hero's stake toward its sign is a
%% rise; against, a fall (one beat per step, so the beat owns every
%% change it stands over -- the same reading realism.lp's own_goal
%% charge uses). Deliberately QUALITATIVE -- rise, fall, turn -- and
%% never a running total: a cumulative fortune number is exactly the
%% kind of horizon-widening value range the engine's numeric layer
%% had to be cured of.
%%
%% The climax is read off the intensity/2 weight table (winedark's
%% @intensity vocabulary, same spelling on purpose): the first beat
%% carrying the peak weight -- the same (peak, beat) pair winedark's
%% arc axis fingerprints, so under an overlay the two derivations
%% agree atom for atom.

%% ========================================================================
#program base.

featureAxis(arc).
featureAxis(turns).

% the fortune track exists where the hero's stakes are declared
fortuneTracked :- protagonist(H), motive(H, _, _).

#show climaxAt/1.

%% ========================================================================
#program step(t).

riseBeat(t) :- acted(t), protagonist(H), motive(H, V, W), W > 0,
               holds(V, value(V, true), t), not holds(V, value(V, true), t-1).
riseBeat(t) :- acted(t), protagonist(H), motive(H, V, W), W < 0,
               holds(V, value(V, true), t-1), not holds(V, value(V, true), t).
fallBeat(t) :- acted(t), protagonist(H), motive(H, V, W), W > 0,
               holds(V, value(V, true), t-1), not holds(V, value(V, true), t).
fallBeat(t) :- acted(t), protagonist(H), motive(H, V, W), W < 0,
               holds(V, value(V, true), t), not holds(V, value(V, true), t-1).

% the net motion: a beat that both gives and takes moves the track
% neither way (the reading is generous, and hero.lp's luck law
% inherits it: only a PURE gain can be an unearned one)
netRise(t) :- riseBeat(t), not fallBeat(t).
netFall(t) :- fallBeat(t), not riseBeat(t).
moved(t, up)   :- netRise(t).
moved(t, down) :- netFall(t).

% the weight each beat carries, off the world's own table
beatWeight(W, t) :- eventName(N, t), intensity(N, W).

%% ========================================================================
#program check(t).

% --- reversals -----------------------------------------------------------
% a turn: two consecutive motions in opposite directions (the
% spacing-immune adjacency realism.lp's see_saw uses)
movedBetween(T1, T2) :- query(t), moved(T1, _), moved(T2, _), moved(TM, _),
                        T1 < TM, TM < T2.
turn(T2) :- query(t), moved(T1, D1), moved(T2, D2), D1 != D2, T1 < T2,
            not movedBetween(T1, T2).
feature(turns, N) :- query(t), fortuneTracked, N = #count{ TT : turn(TT) }.

% --- the climax, and the arc fingerprint ---------------------------------
arcPeak(P)   :- query(t), beatWeight(P, _), P = #max{ W : beatWeight(W, TT) }.
climaxAt(TP) :- arcPeak(P), beatWeight(P, TP), TP = #min{ TT : beatWeight(P, TT) }.
feature(arc, (P, TP)) :- arcPeak(P), climaxAt(TP).

% --- the charges ---------------------------------------------------------
% nothing ever goes wrong: no fall anywhere on the track (rule 16)
implausibility(fortune, charmed_life, TL, w_charmed_life) :-
    query(t), fortuneTracked, closingAt(TL), not netFall(_).

% the track moves, falls, and never once changes direction: the
% simple plot, priced mildly (a straight descent is still a tragedy)
implausibility(fortune, flatline, TL, w_flatline) :-
    query(t), fortuneTracked, closingAt(TL), moved(_, _), netFall(_),
    not turn(_).

% the peak lands outside the final act (climax_final_div of the told
% length): the story spends its biggest beat and then keeps going
implausibility(fortune, early_climax, TP, w_early_climax) :-
    climaxAt(TP), closingAt(TL),
    TP + (TL + climax_final_div - 1) / climax_final_div <= TL.
