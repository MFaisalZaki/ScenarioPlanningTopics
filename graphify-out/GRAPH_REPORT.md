# Graph Report - .  (2026-07-16)

## Corpus Check
- 19 files · ~79,699 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 236 nodes · 428 edges · 10 communities (8 shown, 2 thin omitted)
- Extraction: 88% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.82)
- Token cost: 145,230 input · 0 output

## Community Hubs (Navigation)
- Solver Encodings and Design Rationale
- Diverse Planner and Behaviour-Space Tests
- Generation and Scenario Pipeline
- Benchmarks and Generated Futures Corpus
- GDELT Grounding
- Prose Narrator
- Numeric Planner Acceptance Tests
- Numeric Benchmark Harness
- Environment Setup Script

## God Nodes (most connected - your core abstractions)
1. `ASPDiversePlanner` - 25 edges
2. `Narrator` - 19 edges
3. `GdeltGrounder` - 14 edges
4. `signature.lp — behaviour fingerprint (the archivist)` - 11 edges
5. `Scenario` - 10 edges
6. `parse()` - 10 edges
7. `Portfolio` - 9 edges
8. `EXPLANATION.ar — Arabic project and encodings explanation` - 9 edges
9. `fbi-approach (SMT reference pipeline)` - 9 edges
10. `main()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Plan-recognition grounding (Phase 5 / COSMOS roadmap item (i))` --semantically_similar_to--> `src/gdelt_grounding.py — GDELT grounding`  [INFERRED] [semantically similar]
  PLAN.md → README.md
- `The Board (three-country world setup)` --semantically_similar_to--> `Toy Problem (3 countries)`  [INFERRED] [semantically similar]
  src/briefs.md → benchmarks/RESULTS.md
- `Plausibility Tiers (likely / possible / tail risk)` --semantically_similar_to--> `MaxSMT Plausibility (weak constraints)`  [INFERRED] [semantically similar]
  src/briefs.md → benchmarks/RESULTS.md
- `BehaviourDiversityCounter (BDC)` --semantically_similar_to--> `signature.lp — behaviour fingerprint (the archivist)`  [INFERRED] [semantically similar]
  PLAN.md → ENCODINGS-101.md
- `FBI forbid loop` --semantically_similar_to--> `#project directive — solver-native diversity`  [INFERRED] [semantically similar]
  PLAN.md → ENCODINGS-101.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **The five .lp encodings clingo reads at once** — encodings_101_signature_lp, encodings_101_shape_lp, encodings_101_strata_lp, encodings_101_plausibility_lp, encodings_101_realism_lp, encodings_101_clingo [EXTRACTED 1.00]
- **End-to-end generation pipeline: PDDL/GDELT to briefs** — readme_cameo_v7, readme_gdelt_grounding, plan_aspplanner, readme_aspdiverseplanner, readme_scenario_portfolio, readme_narrate, readme_generate_py [EXTRACTED 1.00]
- **Reified-penalty tier mechanism (pen facts, band ceilings, banded pricing)** — encodings_101_pen_facts, explanation_ar_band_program, explanation_ar_priced_plans, encodings_101_plausibility_tiers, plan_per_class_optima [EXTRACTED 1.00]
- **Full Behaviour Space Encodings (signature + arcs + shape + strata + plausibility)** — benchmarks_results_diversity_signature, benchmarks_results_eventarcs, benchmarks_results_scenarioshape, benchmarks_results_severity_stratum, benchmarks_results_maxsmt_plausibility, benchmarks_results_phase_2_3_behaviour_space [EXTRACTED 1.00]
- **Behaviour-class Enumeration Drivers and Their Equivalence Check** — benchmarks_results_forbid_loop, benchmarks_results_project_enumeration, benchmarks_results_class_count, benchmarks_results_test_class_count_matches_forbid_loop_exhaustion, benchmarks_results_plausible_frontier, benchmarks_results_behaviour_class [EXTRACTED 1.00]
- **Three-country World and Its Shared Numeric State** — src_briefs_alden, src_briefs_borvia, src_briefs_cedra, src_briefs_the_board, src_briefs_war_chest [EXTRACTED 1.00]

## Communities (10 total, 2 thin omitted)

### Community 0 - "Solver Encodings and Design Rationale"
Cohesion: 0.09
Nodes (49): @basename — action-variant suffix stripper, Behaviour class (one representative per distinct future), Chekhov's gun — causal justification of every step, clingo (ASP solver), Cold-start gradient (+3 per skipped ladder rung), ENCODINGS-101: The Encodings, Explained Simply, Great-power deterrence penalty (+8), pen/2 reified penalty facts (+41 more)

### Community 1 - "Diverse Planner and Behaviour-Space Tests"
Cohesion: 0.10
Nodes (33): ASPDiversePlanner, Diverse futures via clingo's #project directive.  The behaviour space lives enti, Every ground signature atom the program admits — the assumable         universe, Toggle the hard cost ceiling `:- cost > bound` (grounding the         band(bound, One solve call under a wall-clock budget: models stream to         on_model (ret, Up to k futures drawn across plausibility tiers — or, with         k=None, EVERY, Exact number of behaviour classes in this stratum (of         plausible-frontier, Up to k futures (k=None: every future the enumeration yields —         complete (+25 more)

### Community 2 - "Generation and Scenario Pipeline"
Cohesion: 0.06
Nodes (29): gdelt_heat_facts(), k_futures(), main(), Generate diverse geopolitical futures from the cameo-v7 world model.  One solver, -k accepts an integer or 'all' (None: every discovered class)., gdeltGold/3 facts for realism.lp from the grounding's statistics     sidecar (No, The problem PDDL path: as given, a bundled world, or freshly     GDELT-grounded, report() (+21 more)

### Community 3 - "Benchmarks and Generated Futures Corpus"
Cohesion: 0.08
Nodes (37): ASPPlanner numeric-fluents Encoding, Behaviour Class, benchmarks/bench_numeric.py, clasp Search, class_count() — exact behaviour-class counts, Diversity Signature, Encode-cost Structural Argument (ASP vs SMT), EventArcs (+29 more)

### Community 4 - "GDELT Grounding"
Cohesion: 0.12
Nodes (13): GdeltGrounder, main(), Ground a cameo-toy (v7) problem in real GDELT event data.  Downloads the GDELT 1, countries: CAMEO/ISO-3 codes or full names, either form.         as_of: ISO date, Accept an ISO-3/CAMEO code or a full country name (either case,         spaces o, The emitted PDDL object name for a country code., War-capability ladder: a 2:1 milex:GDP log blend. Military         expenditure c, Return the day's raw CSV bytes, downloading into the cache on         miss. Retu (+5 more)

### Community 5 - "Prose Narrator"
Cohesion: 0.21
Nodes (8): Narrator, alden -> Alden, united-states -> the United States, mda -> MDA,         borvia-p, The dyad's relation level (symmetric by invariant, one probe         each)., country -> its population group (problem convention: one each)., One line per country: traits, economy, geography, alliances,         unrest., Prose renderer for one problem: setting(), brief(), and the pieces     brief() i, The leading-indicator sentence for a brief: what to watch in the         news fe, (headline, narrative, landing) for one simulated scenario.

### Community 6 - "Numeric Planner Acceptance Tests"
Cohesion: 0.37
Nodes (12): goal(), _mobilized_variant(), names(), parse(), Phase 1 acceptance: ASPPlanner solves the numeric cameo-v7 domain.  Probes the e, mini-gate with peerb also mobilized (so the surprise branch closes);     optiona, test_boolean_regression_still_solves(), test_deterrence_blocks_attacking_mobilized_peer() (+4 more)

## Ambiguous Edges - Review These
- `EventArcs` → `CAMEO Event Codes`  [AMBIGUOUS]
  src/briefs.md · relation: conceptually_related_to

## Knowledge Gaps
- **6 isolated node(s):** `setup.sh script`, `clasp Search`, `Horizon-mode Problem (empty goal)`, `ScenarioShape (full-horizon, no-vacuous, justification)`, `benchmarks/bench_numeric.py` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `EventArcs` and `CAMEO Event Codes`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `main()` connect `Generation and Scenario Pipeline` to `Prose Narrator`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Why does `ASPDiversePlanner` connect `Diverse Planner and Behaviour-Space Tests` to `Generation and Scenario Pipeline`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Why does `Narrator` connect `Prose Narrator` to `Generation and Scenario Pipeline`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `ASPDiversePlanner` (e.g. with `report()` and `test_broke_sanctions_penalty_prices_the_forced_move()`) actually correct?**
  _`ASPDiversePlanner` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `Narrator` (e.g. with `main()` and `Portfolio`) actually correct?**
  _`Narrator` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Scenario` (e.g. with `main()` and `Narrator`) actually correct?**
  _`Scenario` has 2 INFERRED edges - model-reasoned connections that need verification._