"""polybench — the evaluation harness for polyscene.

Two questions, one harness:

    ACCURACY   ground a board as it stood at a past date T, generate
               scenarios, and ask whether any of them is what actually
               happened between T and now. One slurm task per
               (topic, as-of, arm, horizon, budget) cell.

    COST       what a cell costs to produce: seconds and megabytes per
               stage, and where they go.

Nothing here imports polyscene except `runner` and `profiler`, so a
sweep can be generated on a laptop and only the compute nodes carry the
engine — the same split aspbench makes.
"""

__version__ = '0.1.0'
