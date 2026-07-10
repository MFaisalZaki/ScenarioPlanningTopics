"""Plan/state utilities shared across the pipeline: replaying a generated
plan through the simulator and diffing states into fact strings."""

def parse_args(argv=None):
    import argparse
    ap = argparse.ArgumentParser(
        description="Generate diverse geopolitical futures with the FBI planner")
    ap.add_argument("problem", nargs="?", default=None,
                    help="problem PDDL file (default: the cameo-v5 toy problem)")
    ap.add_argument("--gdelt", nargs="+", metavar="CC",
                    help="ground the problem from real GDELT event data for these "
                         "country codes (e.g. --gdelt USA CHN RUS UKR POL BLR), "
                         "then generate from the world as reported")
    ap.add_argument("--days", type=int, default=7,
                    help="GDELT lookback window in days (with --gdelt)")
    ap.add_argument("--as-of", default=None, metavar="YYYY-MM-DD",
                    help="anchor the GDELT window at this date instead of today "
                         "(reproducible regeneration from cache; with --gdelt)")
    ap.add_argument("--horizon", type=int, default=10, help="events per future")
    ap.add_argument("--per-stratum", type=int, default=2,
                    help="futures generated per escalation stratum")
    ap.add_argument("--justified", choices=["outcome", "signature", "none"],
                    default="outcome",
                    help="causal-chain justification mode: every event must leave "
                         "a mark ('signature' forces chains to end in the "
                         "relation vector)")
    ap.add_argument("--arcs", choices=["on", "off"], default="on",
                    help="path-aware diversity: include per-future event arcs "
                         "(who invaded whom, how domestic crises resolved) in "
                         "the behaviour signature, so futures differ as stories, "
                         "not only as end-states")
    ap.add_argument("--strata", choices=["auto", "absolute", "delta"],
                    default="auto",
                    help="stratification scheme: 'absolute' severity strata "
                         "(war/crisis/calm over the final state), 'delta' strata "
                         "relative to the initial state (new-war/escalation/"
                         "resolution/frozen — for grounded worlds, where an "
                         "inherited war makes absolute strata vacuous); 'auto' "
                         "picks delta iff some dyad starts non-neutral")
    args = ap.parse_args(argv)

    if args.gdelt and args.problem:
        ap.error("pass either a problem file or --gdelt, not both")
    return args


def render_briefs(scenarios, setting, strata, horizon):
    """The briefs.md text: a header locating the shared board, then one
    brief per future."""
    lines = [
        "# Generated futures",
        "",
        f"*{len(scenarios)} diverse futures, {horizon} events each, spanning "
        f"{', '.join(name for name, _ in strata)}.*",
        "",
        f"**The board.** {setting}",
    ]
    for i, s in enumerate(scenarios):
        lines += s.brief_lines(i + 1)
    return "\n".join(lines) + "\n"
