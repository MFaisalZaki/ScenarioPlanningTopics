%% hero.lp -- the protagonist's discipline: agency, the comfort zone,
%% the flaw, and the one law in the pack.
%%
%% Four Pixar rules with exact structural counterparts:
%%
%%   Rule 13 -- "Give your characters opinions. Passive/malleable might
%%   seem likable to you as you write, but it's poison to the
%%   audience." A hero who acts fewer than half the told beats pays,
%%   and a climax that is not the hero's own beat pays more.
%%
%%   Rule 6 -- "What is your character good at, comfortable with?
%%   Throw the polar opposite at them." The world lists the comfort
%%   zone (comfortZone/1); a telling where the hero never once acts
%%   outside it pays.
%%
%%   Rule 1 -- "You admire a character for trying more than for their
%%   successes." A hero who wins the want without one of their own
%%   beats ever costing them pays: the prize must be tried for. And
%%   the flaw (hamartia, Poetics XIII): a world that declares one owes
%%   it a scene, and the flaw_bites axis says whether trouble actually
%%   flowed downstream of it -- read along the causal chain, which is
%%   also how the wine-dark rewind game frames its whole question
%%   (which earlier decision ruined this life?).
%%
%%   Rule 19 -- "Coincidences to get characters into trouble are
%%   great; coincidences to get them out of it are cheating." The
%%   pack's one LAW, and it is a signed law: an exogenous fall is
%%   free -- storms may rise, ferries may founder, no charge -- but a
%%   rise must be EARNED: the hero acts it, or it leans on a standing
%%   mark the hero's own earlier beat wrote (the ally repaying a
%%   kindness set up three beats ago), or a posited premise carries
%%   it (abduction: a confessed setup is a setup). Anything else is
%%   deus ex machina -- Poetics XV, "the unraveling of the plot must
%%   arise out of the plot itself" -- and lands in the luck pool,
%%   whose default cap is zero.

%% ========================================================================
#program base.

featureAxis(flaw_bites).

flawDeclared    :- flaw(_).
comfortDeclared :- comfortZone(_).

#show feature/2.

%% ========================================================================
#program step(t).

heroBeat(t) :- actor(A, t), protagonist(A).
heroFall(t) :- netFall(t), heroBeat(t).

flawBeat(t)   :- heroBeat(t), eventName(N, t), flaw(N).
flawShadow(t) :- flawBeat(t).
flawShadow(t) :- chainEdge(TT, t), flawShadow(TT), TT < t.

challengeBeat(t) :- heroBeat(t), eventName(N, t), not comfortZone(N).

% --- rule 19, per beat ---------------------------------------------------
earnedRise(t) :- netRise(t), heroBeat(t).
earnedRise(t) :- netRise(t), supports(TT, t), heroBeat(TT).
earnedRise(t) :- netRise(t), carried(_, t).
implausibility(luck, cheated_rescue, t, w_cheated_rescue) :-
    netRise(t), fortuneTracked, not earnedRise(t).

%% ========================================================================
#program check(t).

heroCount(N) :- query(t), N = #count{ TT : heroBeat(TT) }.
toldCount(N) :- query(t), N = #count{ TT : acted(TT) }.

% rule 13: the hero carries the telling, or pays
implausibility(hero, passive_hero, TL, w_passive_hero) :-
    query(t), protagonist(_), closingAt(TL),
    heroCount(HN), toldCount(N), 2*HN < N.
implausibility(hero, stolen_climax, TP, w_stolen_climax) :-
    query(t), protagonist(_), climaxAt(TP), not heroBeat(TP).

% rule 6: at least one hero beat outside the comfort zone
implausibility(hero, unchallenged, TL, w_unchallenged) :-
    query(t), comfortDeclared, closingAt(TL),
    heroBeat(_), not challengeBeat(_).

% the declared flaw owes the telling a scene...
implausibility(hero, flaw_never_shown, TL, w_flawless) :-
    query(t), flawDeclared, closingAt(TL), heroBeat(_), not flawBeat(_).

% ...and whether it BITES is an axis: some fall lies in its shadow
hasFlawBite :- query(t), netFall(TT), flawShadow(TT).
feature(flaw_bites, yes) :- query(t), flawDeclared, hasFlawBite.
feature(flaw_bites, no)  :- query(t), flawDeclared, not hasFlawBite.

% rule 1: the want is not won for free -- some beat of the hero's own
% must have cost them along the way
implausibility(hero, effortless, TL, w_effortless) :-
    query(t), gotWant, fortuneTracked, closingAt(TL), not heroFall(_).
