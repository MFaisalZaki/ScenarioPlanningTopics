%% craft-tuning.lp -- every #const the craft pack reads, and nothing else.
%%
%% Split out for the same reason the engine splits tuning.lp: clingo
%% rejects a #const declared twice, several of these are read by more
%% than one pack module, and this is the file a run overrides from the
%% command line (`-c luck_budget=6` buys one coincidence). The FORM of
%% every threshold is craft; the right value is a taste, tuned on the
%% fable and offered, not proven.

%% --- placement windows --------------------------------------------------
%% Fractions of the TOLD length (not the horizon): the incident should
%% land in the first 1/spine_opening_div of the telling, the climax in
%% its final 1/climax_final_div -- the three-act proportions (Field,
%% "Screenplay"; Freytag before him), stated loosely enough to fit a
%% six-beat fable and a forty-beat epic alike.
#const spine_opening_div = 3.
#const climax_final_div  = 3.

%% --- the charges --------------------------------------------------------
#const w_cold_open       = 2.  % no "every day" beat before the incident
#const w_late_incident   = 3.  % the world takes too long to turn
#const w_filler          = 3.  % per routine beat, once routine beats
                               % outnumber the story past the incident
#const w_early_climax    = 3.  % the peak lands outside the final act
#const w_flatline        = 2.  % fortune moves but never changes direction
#const w_charmed_life    = 4.  % nothing ever goes wrong (Coats 16)
#const w_passive_hero    = 4.  % the hero acts fewer than half the beats
#const w_stolen_climax   = 5.  % the climax is not the hero's own beat
#const w_unchallenged    = 3.  % the hero never leaves the comfort zone
#const w_flawless        = 2.  % a declared flaw that never shows
#const w_effortless      = 3.  % the want won without the hero ever paying
#const w_cheated_rescue  = 6.  % an unearned rise -- Coats 19, the law

%% --- the pools ----------------------------------------------------------
#const craft_budget = 12.      % spine + fortune + hero, summed per telling
#const luck_budget  = 0.       % rule 19 is a LAW by default; relax with -c
