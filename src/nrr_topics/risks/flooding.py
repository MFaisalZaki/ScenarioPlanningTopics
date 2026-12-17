"""
Major river flooding (NRR 2026, risk 53b: fluvial flooding, significant
impact, 1-5%).

The register's spotlight: around 6.3 million properties in England are at
risk of flooding. The reasonable worst case for river flooding is an event
lasting two weeks in a large urban area, with electricity and
telecommunications lost for several weeks; age, mobility and income decide
who can evacuate or protect a property.

    happenings   heavy_rain            the river rises
                 overtopping(a)        an undefended area floods
                 substation_floods(a)  a flooded area loses power
                 river_falls           the river recedes
    actors       the Environment Agency warns and deploys temporary
                 barriers; the resilience forum evacuates a flooded or
                 powerless area; the distribution network operator restores
                 power once the water is gone
"""

from unified_planning.shortcuts import Not, Or

from nrr_topics.topic import RiskTopic


class Flooding(RiskTopic):
    key = "flooding"
    nrr = "53b"
    title = "Fluvial flooding"
    happenings = ("heavy_rain", "overtopping", "substation_floods", "river_falls")

    def build(self, problem):
        agency, operator, area = (
            self.type("agency"),
            self.type("operator"),
            self.type("area"),
        )
        river_high = self.fluent("river_high")
        warned = self.fluent("warned", a=area)
        defended = self.fluent("defended", a=area)
        flooded = self.fluent("flooded", a=area)
        power_on = self.fluent("power_on", a=area)
        evacuated = self.fluent("evacuated", a=area)

        self.action(
            "heavy_rain",
            {},
            pre=lambda: [Not(river_high())],
            eff=lambda: [(river_high(), True)],
        )
        self.action(
            "overtopping",
            {"a": area},
            pre=lambda a: [river_high(), Not(defended(a)), Not(flooded(a))],
            eff=lambda a: [(flooded(a), True)],
        )
        self.action(
            "substation_floods",
            {"a": area},
            pre=lambda a: [flooded(a), power_on(a)],
            eff=lambda a: [(power_on(a), False)],
        )
        self.action(
            "river_falls",
            {},
            pre=lambda: [river_high()],
            eff=lambda: [(river_high(), False)],
        )
        self.action(
            "issue_warning",
            {"g": agency, "a": area},
            pre=lambda g, a: [river_high(), Not(warned(a))],
            eff=lambda g, a: [(warned(a), True)],
        )
        self.action(
            "deploy_barriers",
            {"g": agency, "a": area},
            pre=lambda g, a: [warned(a), Not(flooded(a)), Not(defended(a))],
            eff=lambda g, a: [(defended(a), True)],
        )
        self.action(
            "evacuate",
            {"g": agency, "a": area},
            # flood water, or a flooded substation, makes homes unliveable
            pre=lambda g, a: [Or(flooded(a), Not(power_on(a))), Not(evacuated(a))],
            eff=lambda g, a: [(evacuated(a), True)],
        )
        self.action(
            "pump_out",
            {"g": agency, "a": area},
            pre=lambda g, a: [flooded(a), Not(river_high())],
            eff=lambda g, a: [(flooded(a), False)],
        )
        self.action(
            "restore_power",
            {"o": operator, "a": area},
            pre=lambda o, a: [Not(flooded(a)), Not(power_on(a))],
            eff=lambda o, a: [(power_on(a), True)],
        )
