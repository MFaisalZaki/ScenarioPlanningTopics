"""
Threats from states and home defence (NRR 2026 spotlight 2; risk 10:
conventional attacks on infrastructure, significant impact, 1-5%).

The register's spotlight: persistent sub-threshold threats from states raise
the chance that the UK is pushed quickly into crisis. Hybrid threats include
large cyber attacks on power grids and sabotage of undersea cables, pipelines
and transport to disrupt essential services; disinformation and the malign
use of social media aim at public trust and community cohesion.

    happenings   services_degrade      a damaged asset takes essential
                                       services down with it
    actors       a hostile state sabotages an asset and exploits the
                 disruption with a disinformation campaign; the government
                 repairs, attributes the attack, sanctions the state and
                 counters the campaign
"""

from unified_planning.shortcuts import Not, Or

from nrr_topics.topic import RiskTopic


class StateThreats(RiskTopic):
    key = "state_threats"
    nrr = "10"
    title = "Threats from states: attacks on infrastructure"
    happenings = ("services_degrade",)
    principals = {"sabotage": (0, None), "repair": (0, None)}

    def build(self, problem):
        state, government, asset = (
            self.type("state"),
            self.type("government"),
            self.type("asset"),
        )
        asset_ok = self.fluent("asset_ok", a=asset)
        services_ok = self.fluent("services_ok")
        evidence = self.fluent("evidence", s=state)
        attributed = self.fluent("attributed", s=state)
        sanctioned = self.fluent("sanctioned", s=state)
        disinformation = self.fluent("disinformation")
        trust_high = self.fluent("trust_high")

        self.action(
            "services_degrade",
            {"a": asset},
            pre=lambda a: [Not(asset_ok(a)), services_ok()],
            eff=lambda a: [(services_ok(), False)],
        )
        self.action(
            "sabotage",
            {"s": state, "a": asset},
            pre=lambda s, a: [asset_ok(a), Not(sanctioned(s))],
            eff=lambda s, a: [(asset_ok(a), False), (evidence(s), True)],
        )
        self.action(
            "spread_disinformation",
            {"s": state},
            # a campaign exploits a crisis already under way
            pre=lambda s: [Not(disinformation()), Not(services_ok())],
            eff=lambda s: [(disinformation(), True), (trust_high(), False)],
        )
        self.action(
            "repair",
            {"g": government, "a": asset},
            pre=lambda g, a: [Not(asset_ok(a))],
            eff=lambda g, a: [(asset_ok(a), True)],
        )
        self.action(
            "restore_services",
            {"g": government},
            pre=lambda g: [Not(services_ok())],
            eff=lambda g: [(services_ok(), True)],
        )
        self.action(
            "attribute",
            {"g": government, "s": state},
            pre=lambda g, s: [evidence(s), Not(attributed(s))],
            eff=lambda g, s: [(attributed(s), True)],
        )
        self.action(
            "sanction",
            {"g": government, "s": state},
            pre=lambda g, s: [attributed(s), Not(sanctioned(s))],
            eff=lambda g, s: [(sanctioned(s), True)],
        )
        self.action(
            "counter_messaging",
            {"g": government},
            pre=lambda g: [Or(disinformation(), Not(trust_high()))],
            eff=lambda g: [(disinformation(), False), (trust_high(), True)],
        )
