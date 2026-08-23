%% tuning.lp -- every #const the engine reads, and nothing else (v3).
%%
%% Split out because clingo rejects a #const declared in two files, and
%% several of these are read by more than one engine module. This is
%% also the file a topic author overrides from the command line
%% (`clingo ... -c w_bolt=6`), so it is kept flat and unburied.
%% Constants are global to the whole program; a -c override on the
%% command line wins over the value here.
%%
%% The form of every threshold is generic; the right VALUE is the
%% domain's to tune.
%%
%% NEW in v2: the objective weights and tier levels, which v1 hardcoded
%% inside roles.lp / consequence.lp / budget.lp, live here too -- a
%% domain can now rebalance the whole objective stack without editing
%% an engine module.

%% ---- story thresholds --------------------------------------------------
#const min_len          = 3.   % fewest told beats a story may have
                               % (capped by the queried horizon)
#const contact_window   = 3.   % pair-contact memory, in beats
#const serious_intensity = 2.  % "serious" coercion: campaigns, clash
#const grave_intensity  = 3.   % "grave": kicking a ruined target
#const capacity_floor   = 0.   % "ruined" means capacity at or below
#const stake_unit       = 5.   % own_goal charges |stake|/stake_unit,
                               % rounded UP (a lost stake is never free)
#const premise_floor    = 2.   % beats a posited premise must carry
#const premise_max      = 1.   % premises the analyst may posit at once
#const bad_faith_window = 3.   % beats within which down-then-up pays
#const hostile_rank     = 2.   % stance rung at/above which the pair's
                               % standing is itself pressure / foe-hood
#const hurt_floor       = 3.   % capacity at/below = "hurting"
                               % (the mutual_hurt driver)
#const strain_floor     = 1.   % capacity at/below = "strained"
                               % (the strain driver)
#const chain_or         = 1.   % 1: a beat licensed through a
                               % disjunctive precondition grounds
                               % support edges from its holding
                               % disjuncts (v1's known seam, closed);
                               % 0: the v1 chain exactly
#const strict_pools     = 0.   % 1: a family charged outside every
                               % declared budget pool is a hard error
                               % (budget.lp's canary; 0 = shown only)

%% ---- charge weights ----------------------------------------------------
#const w_bolt           = 8.
#const w_ladder_jump    = 5.
#const w_bad_faith      = 5.
#const w_see_saw        = 4.
#const w_stutter        = 2.
#const w_retold         = 4.
#const w_loose_thread   = 4.
#const w_kick           = 5.
#const w_unlisted       = 3.   % a class the rarity table forgot

%% ...the opt-in packs' weights (patterns.lp):
#const w_yield          = 8.   % unprovoked_yield  (coherence)
#const w_groundless     = 7.   % groundless_campaign (coherence)
#const w_moot           = 5.   % moot_demand       (coherence)
#const w_dangling       = 5.   % dangling, full rate (dynamics)
#const w_dangling_late  = 2.   % dangling in the last two beats, where
                               % the answer may fall past the horizon
#const w_loaded_gun     = 3.   % loaded_gun        (dynamics)

%% ---- the foresight knobs (NEW in v3; read by budget.lp) ----------------
%% Wild cards and black swans, as tuning rather than rules: CSF's
%% Scenario Planning Plus keeps scenario planning at the core "but taps
%% on a broader suite of tools ... for thinking about black swans and
%% wild cards" -- here, the leash and the direction of the ordinariness
%% machinery the engine already has. At the defaults both are
%% bit-identical to the unknobbed engine.
#const stress       = 100. % the realism leash, in percent: budget.lp
                           % reads every declared poolCap as
                           % (B*stress)/100. 100 = the domain's budgets
                           % exactly; 0 = no pooled implausibility at
                           % all (the most conventional telling the
                           % world admits -- or UNSAT, itself a
                           % finding: every sound story must spend);
                           % 300 = triple leash, the wild-card sweep.
#const polish_sign  = 1.   % the ordinariness tiebreak's direction:
                           % 1 = among otherwise-tied tellings prefer
                           % the LEAST implausible (the default); -1 =
                           % prefer the MOST implausible the budgets
                           % still admit -- the black-swan hunt. Only
                           % tier_polish flips: the tiers above are
                           % untouched, so the story stays as deep and
                           % consequential as ever, merely told
                           % through its strangest admissible variant.
                           % Pair with stress above for a longer leash.

%% ---- objective weights (v1 hardcoded these in the modules) -------------
#const w_exchange       = 1.   % an answered spine beat        (@engage)
#const w_engaged        = 4.   % an engaged antagonist         (@engage)
#const w_supporter      = 2.   % an engaged supporter          (@engage)
#const w_spine_help     = 1.   % each supporter beat ON the spine
#const w_cast           = 8.   % a cast member                 (@outcome)
#const w_breadth        = 1.   % a shifted relation            (@world)
#const w_moved          = 1.   % a counterpart the protagonist moved

%% ---- the objective tiers, named once ------------------------------------
%% The stack, top to bottom: depth > engagement > outcome > world >
%% parsimony > polish. Priorities are ordinary terms, so naming them
%% here both documents the stack and lets an experiment reorder it
%% from the command line.
#const tier_depth     = 4.   % protagonist chain depth (roles.lp)
#const tier_engage    = 3.   % exchange and engagement (roles.lp)
#const tier_outcome   = 2.   % stakes and cast (consequence.lp)
#const tier_world     = 1.   % breadth (consequence.lp)
#const tier_parsimony = 0.   % premise parsimony (abduction.lp)
#const tier_polish    = -1.  % ordinariness tiebreak (budget.lp)
