%% tuning.lp -- every #const the engine reads, and nothing else (v4).
%%
%% Split out because clingo rejects a #const declared in two files, and
%% this is the file a topic author overrides from the command line
%% (`clingo ... -c w_bolt=6`), so it is kept flat and unburied.
%% Constants are global to the whole program; a -c override on the
%% command line wins over the value here.
%%
%% The form of every threshold is generic; the right VALUE is the
%% domain's to tune. As further layers are re-added, their thresholds
%% and weights come home to this file.

%% ---- story thresholds (scenario-core.lp, world.lp) ----------------------
#const min_len          = 3.   % fewest told beats a story may have
                               % (capped by the queried horizon)
#const contact_window   = 3.   % pair-contact memory, in beats
#const serious_intensity = 2.  % "serious" coercion
#const grave_intensity  = 3.   % "grave": kicking a ruined target
#const capacity_floor   = 0.   % "ruined" means capacity at or below
#const stake_unit       = 5.   % own_goal charges |stake|/stake_unit,
                               % rounded UP (a lost stake is never free)
#const bad_faith_window = 3.   % beats within which down-then-up pays
#const hostile_rank     = 2.   % stance rung at/above which the pair's
                               % standing is itself foe-hood (drivers)
#const hurt_floor       = 3.   % capacity at/below = "hurting"
                               % (the mutual_hurt driver)
#const strain_floor     = 1.   % capacity at/below = "strained"
                               % (the strain driver)
#const strict_pools     = 0.   % 1: a family charged outside every
                               % declared budget pool is a hard error
                               % (budget.lp's canary; 0 = shown only)

%% ---- internal consistency and relevance (chain.lp, consistency.lp,
%% relevance.lp) -----------------------------------------------------------
#const chain_or         = 1.   % 1: a beat licensed through a
                               % disjunctive precondition grounds
                               % support edges from its holding
                               % disjuncts; 0: conjunctive-only chain
#const connected        = 1.   % diachronic consistency's regime:
                               % 1 = HARD, an ungrounded non-opening
                               % beat is not a scenario; 0 = the
                               % budgeted v3 `episodic` charge in the
                               % `continuity` family instead
#const w_loose_thread   = 4.   % the episodic charge's weight
                               % (connected=0 only)
#const relevance_strict = 0.   % 1: every told beat must lie in the
                               % backward chain-closure from the
                               % focal-writing beats (no irrelevant
                               % subplots); 0: the floor only

%% ---- charge weights (plausibility.lp) ----------------------------------------
#const w_bolt           = 8.
#const w_ladder_jump    = 5.
#const w_bad_faith      = 5.
#const w_see_saw        = 4.
#const w_stutter        = 2.
#const w_retold         = 4.
#const w_kick           = 5.
#const w_unlisted       = 3.   % a class the rarity table forgot

%% ---- the plausibility knobs (budget.lp) ---------------------------------
#const stress       = 100. % the plausibility leash, in percent:
                           % reads every declared poolCap as
                           % (B*stress)/100. 100 = the domain's budgets
                           % exactly; 0 = no pooled implausibility at
                           % all (the most conventional telling the
                           % world admits -- or UNSAT, itself a
                           % finding); 300 = triple leash, the
                           % wild-card sweep.
#const polish_sign  = 1.   % the ordinariness tiebreak's direction:
                           % 1 = among otherwise-tied tellings prefer
                           % the LEAST implausible (the default); -1 =
                           % prefer the MOST implausible the budgets
                           % still admit -- the black-swan hunt.

%% ---- the objective tiers ------------------------------------------------
%% Only the bottom tier exists so far: the ordinariness tiebreak. The
%% story tiers return with their layers, above it.
#const tier_polish    = -1.  % ordinariness tiebreak (budget.lp)

%% ---- perception (perception.lp) -----------------------------------------
#const w_unknowable = 6.   % acting on what the actor could not know
                           % (the knowledge family's one charge)
