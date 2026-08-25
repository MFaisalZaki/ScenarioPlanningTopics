%% detroit-facts.lp -- the Detroit topic's vocabulary tables, as data.
%%
%% The same two-table split as the fable's facts file: what every
%% polyscene topic supplies the ENGINE, then the STORY BIBLE the
%% braintrust craft pack reads. One table is deliberately absent:
%% playable/1, the protagonist menu the election draws from, arrives
%% through the facts() channel per run -- all three heroes by default,
%% one when the driver pins --hero.

#program base.

%% --- the principals ------------------------------------------------------
%% Alice is not an agent (she is carried, not acting), and neither are
%% the authorities: the state moves without the pair machinery having
%% a view of it.
agent(constant(@q("connor"))).
agent(constant(@q("markus"))).
agent(constant(@q("kara"))).
agent(constant(@q("north"))).
agent(constant(@q("hank"))).
agent(constant(@q("todd"))).

%% --- the foil table: whose story elects which opposition ----------------
foil(constant(@q("connor")), constant(@q("markus"))).
foil(constant(@q("markus")), constant(@q("connor"))).
foil(constant(@q("kara")),   constant(@q("todd"))).

%% --- what each of them is playing for ------------------------------------
%% One table serves the engine's stakes tier AND the craft pack's
%% fortune track: under the election, each telling's rises and falls
%% are read off the ELECTED hero's rows.
motive(constant(@q("kara")), variable((@q("safe"), constant(@q("alice")))), 10).
motive(constant(@q("kara")), variable(@q("bonded")), 5).
motive(constant(@q("kara")), variable(@q("cared-for")), 2).
motive(constant(@q("kara")), variable(@q("todd-raging")), -3).
motive(constant(@q("kara")), variable((@q("taken"), constant(@q("kara")))), -8).

motive(constant(@q("connor")), variable(@q("a-lead")), 2).
motive(constant(@q("connor")), variable(@q("jericho-known")), 3).
motive(constant(@q("connor")), variable(@q("hank-friend")), 4).
motive(constant(@q("connor")), variable((@q("taken"), constant(@q("kara")))), 2).
motive(constant(@q("connor")), variable(@q("defied")), -2).

motive(constant(@q("markus")), variable(@q("freedom-won")), 10).
motive(constant(@q("markus")), variable((@q("opinion"), constant(@q("sympathetic")))), 4).
motive(constant(@q("markus")), variable(@q("blood-demanded")), -2).
motive(constant(@q("markus")), variable(@q("burned")), -3).
motive(constant(@q("markus")), variable(@q("movement-crushed")), -9).

motive(constant(@q("north")), variable(@q("freedom-won")), 6).
motive(constant(@q("north")), variable(@q("burned")), 3).
motive(constant(@q("hank")),  variable(@q("hank-friend")), 4).
motive(constant(@q("todd")),  variable((@q("deviant"), constant(@q("kara")))), -2).

%% --- standing relations --------------------------------------------------
tiePair(constant(@q("todd")),   constant(@q("kara"))).
tiePair(constant(@q("connor")), constant(@q("hank"))).
tiePair(constant(@q("markus")), constant(@q("north"))).

%% --- who did what to whom (@directed) ------------------------------------
directedPos(@q("the-rage"), 0, 1).
directedPos(@q("stand-between"), 0, 1).
directedPos(@q("run-them-down"), 0, 1).
directedPos(@q("let-them-run"), 0, 1).
directedPos(@q("save-your-partner"), 0, 1).
directedPos(@q("corner-the-leader"), 0, 1).
directedPos(@q("stand-your-ground"), 0, 1).
directedPos(@q("draw-on-markus"), 0, 1).
directedPos(@q("north-demands-blood"), 0, 1).

%% --- the coercion ladder (engine realism; the clashes each foil owes) ----
actionIntensity(@q("the-rage"), 3).           actionSign(@q("the-rage"), pos).
actionIntensity(@q("stand-between"), 2).      actionSign(@q("stand-between"), pos).
actionIntensity(@q("run-them-down"), 3).      actionSign(@q("run-them-down"), pos).
actionIntensity(@q("corner-the-leader"), 3).  actionSign(@q("corner-the-leader"), pos).
actionIntensity(@q("stand-your-ground"), 2).  actionSign(@q("stand-your-ground"), pos).
actionIntensity(@q("draw-on-markus"), 4).     actionSign(@q("draw-on-markus"), pos).
actionIntensity(@q("north-demands-blood"), 2). actionSign(@q("north-demands-blood"), pos).
actionIntensity(@q("let-them-run"), 1).       actionSign(@q("let-them-run"), neg).
actionIntensity(@q("save-your-partner"), 1).  actionSign(@q("save-your-partner"), neg).

%% --- base rates ----------------------------------------------------------
rarity(@q("examine-the-scene"), 1).    rarity(@q("cross-the-city"), 1).
rarity(@q("shelter-for-the-night"), 1). rarity(@q("keep-her-warm"), 1).
rarity(@q("the-rage"), 2).             rarity(@q("stand-between"), 2).
rarity(@q("flee-into-the-night"), 1).  rarity(@q("cross-the-border"), 2).
rarity(@q("take-what-you-need"), 1).
rarity(@q("the-checkpoint"), 2).       rarity(@q("run-them-down"), 2).
rarity(@q("let-them-run"), 1).         rarity(@q("save-your-partner"), 1).
rarity(@q("find-jericho"), 2).         rarity(@q("corner-the-leader"), 2).
rarity(@q("stand-your-ground"), 1).    rarity(@q("turn-deviant"), 2).
rarity(@q("draw-on-markus"), 3).       rarity(@q("wake-the-army"), 2).
rarity(@q("the-accusation"), 2).       rarity(@q("seize-the-airwaves"), 2).
rarity(@q("march-in-silence"), 2).     rarity(@q("north-demands-blood"), 1).
rarity(@q("burn-the-district"), 2).    rarity(@q("raise-the-song"), 3).
rarity(@q("storm-the-camp"), 3).       rarity(@q("the-crackdown"), 2).
rarity(@q("leaderless-collapse"), 2).
sustainedClass(@q("cross-the-city")).

%% ========================================================================
%% THE STORY BIBLE -- what the braintrust craft pack asks of a world.
%% ========================================================================

%% The want/need frame grades the CITY, not the elected hero: the
%% telling's macro-question is the revolution, whoever carries the
%% camera. Sweet = the song (freedom, and the city won over). Hollow
%% = the storm (freedom, and a city afraid of you). Tragic = the
%% crackdown. A Kara telling closing (safe alice) under a hostile,
%% crushed Detroit reads tragic in the large -- the honest reading.
want(variable(@q("freedom-won"))).
need(variable((@q("opinion"), constant(@q("sympathetic"))))).

%% the dark choices: the machine's zeal, the movement's fire, and
%% what running with a child makes you willing to take
flaw(@q("run-them-down")).
flaw(@q("draw-on-markus")).
flaw(@q("burn-the-district")).
flaw(@q("take-what-you-need")).

%% what the heroes are good at (the union of their comfort zones)
comfortZone(@q("examine-the-scene")).
comfortZone(@q("cross-the-city")).
comfortZone(@q("shelter-for-the-night")).
comfortZone(@q("keep-her-warm")).

%% the city's "every day"
routine(@q("examine-the-scene")).
routine(@q("cross-the-city")).
routine(@q("shelter-for-the-night")).
routine(@q("keep-her-warm")).

%% each schema's dramatic weight (the climax is read off this table)
intensity(@q("examine-the-scene"), 1).
intensity(@q("cross-the-city"), 1).
intensity(@q("shelter-for-the-night"), 1).
intensity(@q("keep-her-warm"), 1).
intensity(@q("the-rage"), 3).
intensity(@q("stand-between"), 3).
intensity(@q("flee-into-the-night"), 2).
intensity(@q("take-what-you-need"), 2).
intensity(@q("cross-the-border"), 4).
intensity(@q("the-checkpoint"), 4).
intensity(@q("run-them-down"), 4).
intensity(@q("let-them-run"), 2).
intensity(@q("save-your-partner"), 3).
intensity(@q("find-jericho"), 2).
intensity(@q("corner-the-leader"), 3).
intensity(@q("stand-your-ground"), 2).
intensity(@q("turn-deviant"), 3).
intensity(@q("draw-on-markus"), 4).
intensity(@q("wake-the-army"), 3).
intensity(@q("the-accusation"), 3).
intensity(@q("seize-the-airwaves"), 3).
intensity(@q("march-in-silence"), 3).
intensity(@q("north-demands-blood"), 2).
intensity(@q("burn-the-district"), 3).
intensity(@q("raise-the-song"), 4).
intensity(@q("storm-the-camp"), 4).
intensity(@q("the-crackdown"), 4).
intensity(@q("leaderless-collapse"), 3).

%% the terminal lines: two ways won, two ways lost
endingNeed((variable(@q("freedom-won")),), variable(@q("freedom-won"))).
endingNeed((variable((@q("safe"), constant(@q("alice")))),),
           variable((@q("safe"), constant(@q("alice"))))).
endingNeed((variable(@q("movement-crushed")),), variable(@q("movement-crushed"))).
endingNeed((variable((@q("taken"), constant(@q("kara")))),),
           variable((@q("taken"), constant(@q("kara"))))).

%% ========================================================================
%% The diversity axes: the flowchart's own branch labels.
%% ========================================================================

featureAxis(public_opinion).
ladderAxis(public_opinion, @q("opinion")).

featureAxis(did_raise_the_song).
deedAxis(did_raise_the_song, @q("raise-the-song")).
featureAxis(did_storm_the_camp).
deedAxis(did_storm_the_camp, @q("storm-the-camp")).
featureAxis(did_turn_deviant).
deedAxis(did_turn_deviant, @q("turn-deviant")).
featureAxis(did_draw_on_markus).
deedAxis(did_draw_on_markus, @q("draw-on-markus")).
featureAxis(did_let_them_run).
deedAxis(did_let_them_run, @q("let-them-run")).
featureAxis(did_run_them_down).
deedAxis(did_run_them_down, @q("run-them-down")).
featureAxis(did_burn_the_district).
deedAxis(did_burn_the_district, @q("burn-the-district")).
featureAxis(did_march_in_silence).
deedAxis(did_march_in_silence, @q("march-in-silence")).
featureAxis(did_cross_the_border).
deedAxis(did_cross_the_border, @q("cross-the-border")).
featureAxis(did_wake_the_army).
deedAxis(did_wake_the_army, @q("wake-the-army")).
