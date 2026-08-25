%% fable-facts.lp -- the fable's vocabulary tables, as data.
%%
%% Two tables in one file, and the split is the whole demonstration:
%%
%%   1. what every polyscene topic supplies the ENGINE (agents, the
%%      hero, motives, ties, the @directed positions, an intensity
%%      ladder for the coercive beats);
%%
%%   2. the STORY BIBLE the craft pack reads (want, need, flaw,
%%      comfort zone, routine, the @intensity weights, the terminal
%%      lines) -- and note how short it is: a dozen lines of tables
%%      plus one weight per schema. That is the pack's claim made
%%      concrete: the craft is rules, stated once in craft/, and a
%%      new world buys ALL of it with the section below.
%%
%% Kept separate from fable.lp on purpose, exactly as winedark keeps
%% its facts: the rules file names nothing of this world and stays
%% loadable against any other. When the domain changes, THIS file is
%% edited to match, by hand.

#program base.

%% --- the principals (the weather is deliberately absent) ----------------
agent(constant(@q("scrap"))).
agent(constant(@q("barnacle"))).
agent(constant(@q("sleek"))).
focalHero(constant(@q("scrap"))).
antagonist(constant(@q("sleek"))).

%% --- what Scrap is playing for (the engine's stakes, and the craft
%% pack's fortune track -- one table serves both) -------------------------
motive(constant(@q("scrap")), variable(@q("cup-won")), 8).
motive(constant(@q("scrap")), variable(@q("trusted")), 10).
motive(constant(@q("scrap")), variable(@q("talked-about")), 2).
motive(constant(@q("scrap")), variable(@q("race-lost")), -2).
motive(constant(@q("scrap")), variable(@q("passed-him-by")), -4).
motive(constant(@q("scrap")), variable(@q("aground")), -5).
motive(constant(@q("scrap")), variable((@q("foundering"), constant(@q("barnacle")))), -6).
motive(constant(@q("scrap")), variable(@q("wrecked")), -9).
%% ...and the rival minds her winning: his stake in her cup
motive(constant(@q("sleek")), variable(@q("cup-won")), -6).

%% --- standing relations --------------------------------------------------
tieFluent(@q("favour")).
tieFluent(@q("rival")).

%% --- who did what to whom (@directed) ------------------------------------
directedPos(@q("taunt"), 0, 1).
directedPos(@q("boast"), 0, 1).
directedPos(@q("mend-the-mooring"), 0, 1).
directedPos(@q("tow-him-in"), 0, 1).
directedPos(@q("stand-on"), 0, 1).
directedPos(@q("pull-him-free"), 0, 1).

%% --- the coercion ladder (engine realism; the taunt is the clash the
%% antagonist role must punch) ---------------------------------------------
actionIntensity(@q("taunt"), 2).      actionSign(@q("taunt"), pos).
actionIntensity(@q("boast"), 2).      actionSign(@q("boast"), pos).
actionIntensity(@q("stand-on"), 2).   actionSign(@q("stand-on"), pos).
actionIntensity(@q("mend-the-mooring"), 1). actionSign(@q("mend-the-mooring"), neg).
actionIntensity(@q("tow-him-in"), 2). actionSign(@q("tow-him-in"), neg).
actionIntensity(@q("pull-him-free"), 1). actionSign(@q("pull-him-free"), neg).

%% --- base rates (novelty family): the harbour's ordinary day is
%% ordinary, the weather less so ------------------------------------------
rarity(@q("practice-turn"), 1).      rarity(@q("mend-the-mooring"), 1).
rarity(@q("steam"), 1).              rarity(@q("challenge-the-harbour"), 1).
rarity(@q("taunt"), 1).              rarity(@q("boast"), 1).
rarity(@q("enter-the-race"), 1).     rarity(@q("round-the-point"), 1).
rarity(@q("shave-the-sands"), 2).    rarity(@q("take-the-cup"), 1).
rarity(@q("tow-him-in"), 1).         rarity(@q("stand-on"), 2).
rarity(@q("the-norther-rises"), 2).  rarity(@q("the-ferry-founders"), 2).
rarity(@q("the-sands-take-you"), 2). rarity(@q("the-tide-lifts-you"), 2).
rarity(@q("pull-him-free"), 1).      rarity(@q("the-norther-breaks-you"), 3).
sustainedClass(@q("steam")).

%% ========================================================================
%% THE STORY BIBLE -- everything the craft pack asks of a world.
%% ========================================================================

%% what she wants, and what she needs
want(variable(@q("cup-won"))).
need(variable(@q("trusted"))).

%% her flaw: showing off
flaw(@q("shave-the-sands")).
flaw(@q("boast")).

%% what she is good at and comfortable with (rule 6 throws the rest)
comfortZone(@q("practice-turn")).
comfortZone(@q("mend-the-mooring")).
comfortZone(@q("steam")).
%% note: tow-him-in is NOT comfort. Towing is her job; towing in a
%% gale, with the race running away from her, is the polar opposite.

%% the harbour's "every day" (Adams' spine: the equilibrium)
routine(@q("practice-turn")).
routine(@q("mend-the-mooring")).
routine(@q("steam")).

%% each schema's dramatic weight (@intensity -- the climax is read
%% off this table, exactly as winedark's arc axis reads its own)
intensity(@q("practice-turn"), 1).
intensity(@q("mend-the-mooring"), 1).
intensity(@q("steam"), 1).
intensity(@q("challenge-the-harbour"), 2).
intensity(@q("taunt"), 2).
intensity(@q("boast"), 2).
intensity(@q("enter-the-race"), 1).
intensity(@q("shave-the-sands"), 3).
intensity(@q("round-the-point"), 2).
intensity(@q("the-norther-rises"), 3).
intensity(@q("the-ferry-founders"), 3).
intensity(@q("tow-him-in"), 4).
intensity(@q("stand-on"), 3).
intensity(@q("take-the-cup"), 3).
intensity(@q("the-sands-take-you"), 3).
intensity(@q("the-tide-lifts-you"), 1).
intensity(@q("pull-him-free"), 2).
intensity(@q("the-norther-breaks-you"), 4).

%% the terminal lines (@done / @fail): a telling must close on one.
%% A line IS its conjunction -- the identifying term is the tuple of
%% its own atoms, winedark's fateNeed design.
endingNeed((variable(@q("cup-won")),),  variable(@q("cup-won"))).
endingNeed((variable(@q("trusted")),),  variable(@q("trusted"))).
endingNeed((variable(@q("wrecked")),),  variable(@q("wrecked"))).

%% and the knob a run may turn: pin the flavour of the close.
%% Left off here; the driver's --resolution flag injects it.
%% askResolution(bittersweet).
