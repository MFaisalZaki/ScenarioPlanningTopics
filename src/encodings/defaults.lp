%% defaults.lp — the standing run configuration, as facts.
%%
%% WHAT IT DOES: every solve asks the full question by default — the
%% solver ELECTS the focal country (electFocal), breadth outranks
%% plausibility (maximizeLadderShifts), and all four narrative shapes
%% constrain the story. These are the same enabling facts the driver
%% emits for the task attributes (task.focal, task.maximize_shifts,
%% task.shapes); kept here as encoding-level defaults so the product
%% needs no flags. A named task.focal still works under electFocal:
%% its focalCountry fact satisfies the election's exactly-one choice.
%%
%% Tests exercise the bare engine — conftest.py drops this file from
%% CAMEOScenarioGenerator.ENCODINGS so every feature is tested in
%% isolation; tests/test_defaults.py covers this configuration.

electFocal.
maximizeLadderShifts.
shape("escalation").
shape("crisis_diplomacy").
shape("multi_theater").
shape("plot").
