%% tuning.lp -- every #const the engine reads, and nothing else.
%%
%% Split out because clingo rejects a #const declared in two files, and
%% several of these (e.g. serious_intensity, grave_intensity) are read
%% by more than one engine module. This is also the file a topic author
%% overrides from the command line (`clingo ... -c w_bolt=6`), so it is
%% kept flat and unburied. Constants are global to the whole program;
%% a -c override on the command line wins over the value here.
%%
%% The form of every threshold is generic; the right VALUE is the
%% domain's to tune.

#const min_len          = 3.   % fewest told beats a story may have
                               % (capped by the queried horizon)
#const contact_window   = 3.   % pair-contact memory, in beats
#const serious_intensity = 2.  % "serious" coercion: campaigns, clash
#const grave_intensity  = 3.   % "grave": kicking a ruined target
#const capacity_floor   = 0.   % "ruined" means capacity at or below
#const stake_unit       = 5.   % own_goal charges |stake|/stake_unit,
                               % rounded UP (a lost stake is never free)
#const premise_floor    = 2.   % beats a posited premise must carry
#const bad_faith_window = 3.   % beats within which down-then-up pays
#const w_bolt           = 8.
#const w_ladder_jump    = 5.
#const w_bad_faith      = 5.
#const w_see_saw        = 4.
#const w_stutter        = 2.
#const w_retold         = 4.
#const w_loose_thread   = 4.
#const w_kick           = 5.
#const w_unlisted       = 3.   % a class the rarity table forgot
