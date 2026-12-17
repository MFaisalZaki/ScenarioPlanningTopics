"""
Terrorist attack in a publicly accessible location (NRR 2026, risk 3:
significant impact, >25%).

The register's spotlight: attack methods include vehicles, knives,
explosives and fire, with deliberate intent to harm in public spaces; attacks
cause deaths, injuries and lasting psychological harm, and investigations and
damage can close transport infrastructure for long periods.

    happenings   radicalisation(c)     a cell starts plotting
                 tip_off(c)            intelligence on a plotting cell
    actors       a cell attacks a venue; counter-terrorism policing raises
                 the threat level, arrests a known cell and cordons an
                 attack site (closing transport); a venue operator secures
                 its venue when the threat is raised
"""

from unified_planning.shortcuts import Not

from nrr_topics.topic import RiskTopic


class Terrorism(RiskTopic):
    key = "terrorism"
    nrr = "3"
    title = "Terrorist attack in a publicly accessible location"
    happenings = ("radicalisation", "tip_off")
    # an operator secures its own venue: the venue is not a target actor
    principals = {"secure_venue": (0, None)}

    def build(self, problem):
        cell, force = self.type("cell"), self.type("force")
        operator, venue = self.type("operator"), self.type("venue")
        plotting = self.fluent("plotting", c=cell)
        detected = self.fluent("detected", c=cell)
        disrupted = self.fluent("disrupted", c=cell)
        threat_severe = self.fluent("threat_severe")
        runs = self.fluent("runs", o=operator, v=venue)
        secured = self.fluent("secured", v=venue)
        attacked = self.fluent("attacked", v=venue)
        cordoned = self.fluent("cordoned", v=venue)
        transport_closed = self.fluent("transport_closed")

        self.action(
            "radicalisation",
            {"c": cell},
            pre=lambda c: [Not(plotting(c)), Not(disrupted(c))],
            eff=lambda c: [(plotting(c), True)],
        )
        self.action(
            "tip_off",
            {"c": cell},
            pre=lambda c: [plotting(c), Not(detected(c))],
            eff=lambda c: [(detected(c), True)],
        )
        self.action(
            "attack",
            {"c": cell, "v": venue},
            pre=lambda c, v: [plotting(c), Not(disrupted(c)), Not(secured(v))],
            eff=lambda c, v: [(attacked(v), True), (plotting(c), False)],
        )
        self.action(
            "raise_threat_level",
            {"f": force},
            pre=lambda f: [Not(threat_severe())],
            eff=lambda f: [(threat_severe(), True)],
        )
        self.action(
            "arrest",
            {"f": force, "c": cell},
            pre=lambda f, c: [detected(c), plotting(c)],
            eff=lambda f, c: [(disrupted(c), True), (plotting(c), False)],
        )
        self.action(
            "cordon_site",
            {"f": force, "v": venue},
            pre=lambda f, v: [attacked(v), Not(cordoned(v))],
            eff=lambda f, v: [(cordoned(v), True), (transport_closed(), True)],
        )
        self.action(
            "secure_venue",
            {"o": operator, "v": venue},
            pre=lambda o, v: [runs(o, v), threat_severe(), Not(secured(v))],
            eff=lambda o, v: [(secured(v), True)],
        )
