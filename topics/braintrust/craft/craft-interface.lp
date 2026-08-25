%% craft-interface.lp -- the seam between the craft pack and a world.
%%
%% The braintrust pack (spine.lp, fortune.lp, hero.lp beside this file)
%% encodes rules of good storytelling from the craft literature -- the
%% Pixar story rules, Kenn Adams' story spine, Aristotle's Poetics --
%% the way the engine's foresight instruments encode the CSF handbook:
%% generically. No file in this pack names a fluent, an action class or
%% a constant of any world. Everything world-shaped arrives as DATA
%% through the predicates declared here -- a world's STORY BIBLE -- and
%% every rule reading them goes quiet when a world supplies none, so
%% the pack loads over any topic (the test fixtures included) without
%% being asked to.
%%
%% The pack is written engine-shaped on purpose: its destiny, once it
%% has proved itself on a second and third world, is to move into
%% src/polyscene/ unchanged -- the road forks() and the weave took out
%% of the winedark topic.
%%
%% ========================================================================
%% WORLD -> PACK: the story bible. All #defined; a world that answers
%% none of it gets read-outs where they still mean something and no
%% charge anywhere.
%%
%%   want(V)
%%     The prize the hero PURSUES -- the external goal, as a compiled
%%     state term (variable(...)). Several facts conjoin: the want is
%%     won only when every listed atom holds at the close.
%%
%%   need(V)
%%     What the hero actually NEEDS -- the internal truth, same form.
%%     Want and need are the standard Pixar analysis (Movshovitz,
%%     "Pixar Storytelling"): the signature ending gives the need and
%%     costs the want. Declaring both unlocks the resolution axis.
%%
%%   flaw(Class)
%%     Action classes that ENACT the hero's flaw -- Aristotle's
%%     hamartia (Poetics XIII), the boast, the shortcut, the lie.
%%
%%   comfortZone(Class)
%%     What the hero is good at and comfortable with -- Coats' rule 6
%%     names the list so the story can throw the polar opposite.
%%
%%   routine(Class)
%%     The "Every day..." classes (Adams' story spine): beats that
%%     maintain the opening equilibrium. Everything else can break it,
%%     and the first beat that does is the incident, the spine's
%%     "But one day...".
%%
%%   intensity(Class, W)
%%     Each schema's dramatic weight, the same table the winedark
%%     topic authors as `@intensity` -- the SAME spelling on purpose,
%%     so an existing table feeds this pack unchanged. The climax is
%%     read off it.
%%
%%   endingNeed(E, X)
%%     The terminal lines a telling must close on -- winedark's
%%     fateNeed/2 design, lifted: E identifies a line (by convention
%%     the tuple of its own atoms), X is one atom of its conjunction,
%%     lines disjoin. Declaring any line arms the closing law (Coats'
%%     rule 7: endings before middles). A world declaring none keeps
%%     solving.
%%
%%   askResolution(R)
%%     OPTIONAL, per run: pin the resolution quadrant (sweet |
%%     bittersweet | hollow | tragic) the telling must close in --
%%     rule 7 again, as backcasting: name the ending's flavour, get
%%     the soundest story that earns it. UNSAT when the world admits
%%     none, and that is an answer.
%%
#defined want/1.
#defined need/1.
#defined flaw/1.
#defined comfortZone/1.
#defined routine/1.
#defined intensity/2.
#defined endingNeed/2.
#defined askResolution/1.

%% The pack also reads the ENGINE interface a topic already supplies --
%% protagonist/1 (whose story), motive/3 (the fortune track is priced
%% off the hero's declared stakes) -- and engine read-backs declared in
%% encodings/interface.lp (eventName, actor, chainEdge, implausibility).
%% Beyond those, it cites optional engine layers; #defined here so a
%% subset load keeps the pack quiet rather than unground:
#defined grounded/1.    % chain.lp -- the beat follows from an earlier one
#defined supports/2.    % chain.lp -- the specific standing mark it reads
#defined firstBeat/1.   % chain.lp -- the telling's opener
#defined carried/2.     % abduction.lp -- a posited premise licenses the beat

%% ========================================================================
%% PACK -> WORLD (and to the narrator): the read-backs, all shown.
%%
%%   beatRole(T, Role)     the spine phase of each told beat:
%%                         once_upon_a_time | one_day | because_of_that
%%                         | and_then | until_finally
%%   incidentAt(T)         the beat that breaks the equilibrium
%%   climaxAt(T)           the first beat carrying the peak weight
%%   resolution(R)         the want/need quadrant the telling closed in
%%   endingClosed(E, T)    which terminal line closed it
%%
%% And the feature axes the pack enrols for the diversity machinery:
%% ending, resolution, arc, turns, flaw_bites -- declared as FACTS
%% beside their rules (features.lp grounds its spreadAxis external over
%% featureAxis/1, and a rule head would not be there yet).

%% ========================================================================
%% The craft budget. Charges from this pack land on the engine's
%% ordinary implausibility/4 bus in families of their own -- spine,
%% fortune, hero, luck -- and the pack, owning the families, also owns
%% their pools. Craft debts never trade off against a world's realism
%% budgets.
%%
%% The luck pool is separate and its default cap is ZERO: Coats' rule
%% 19 is stated as a law, not a preference ("coincidences to get
%% characters out of trouble are cheating"), so an unearned rescue is
%% inadmissible outright unless the run relaxes -c luck_budget.

#program base.
inPool(spine,   craft).
inPool(fortune, craft).
inPool(hero,    craft).
inPool(luck,    luck).

#program check(t).
poolCap(craft, craft_budget, t) :- query(t).
poolCap(luck,  luck_budget,  t) :- query(t).
