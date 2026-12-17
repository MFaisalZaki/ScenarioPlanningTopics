"""
Water supply interruption (NRR 2026, risk 38: water infrastructure failure or
loss of drinking water, catastrophic impact, 5-25%; and the new risk
"cyber attack: water infrastructure").

The register's spotlight: supply can be lost to accidental damage or to a
cyber attack on its control systems. Loss of water and wastewater services
is an immediate public-health risk; hospitals, schools and care homes
struggle without water unless tankers or bottled water reach them; if
hundreds of thousands are cut off, or for weeks, the response may be
overwhelmed and evacuation considered.

    happenings   treatment_failure     a treatment works stops (accident)
                 contamination(p)      unsafe water reaches a place
                 main_burst(p)         a trunk main bursts
    actors       a hostile group attacks the works' control systems;
                 the water company restores treatment, flushes the network
                 and repairs mains; the resilience forum brings bottled
                 water and, failing that, evacuates
"""

from unified_planning.shortcuts import Not

from nrr_topics.topic import RiskTopic


class WaterSupply(RiskTopic):
    key = "water_supply"
    nrr = "38"
    title = "Water infrastructure failure or loss of drinking water"
    happenings = ("treatment_failure", "contamination", "main_burst")

    def build(self, problem):
        company, agency = self.type("company"), self.type("agency")
        group, place = self.type("group"), self.type("place")
        treatment_ok = self.fluent("treatment_ok")
        supply_ok = self.fluent("supply_ok", p=place)
        safe = self.fluent("safe", p=place)
        alt_water = self.fluent("alt_water", p=place)
        evacuated = self.fluent("evacuated", p=place)

        self.action(
            "treatment_failure",
            {},
            pre=lambda: [treatment_ok()],
            eff=lambda: [(treatment_ok(), False)],
        )
        self.action(
            "contamination",
            {"p": place},
            pre=lambda p: [Not(treatment_ok()), safe(p)],
            eff=lambda p: [(safe(p), False)],
        )
        self.action(
            "main_burst",
            {"p": place},
            pre=lambda p: [supply_ok(p)],
            eff=lambda p: [(supply_ok(p), False)],
        )
        self.action(
            "attack_controls",
            {"x": group, "c": company},
            pre=lambda x, c: [treatment_ok()],
            eff=lambda x, c: [(treatment_ok(), False)],
        )
        self.action(
            "restore_treatment",
            {"c": company},
            pre=lambda c: [Not(treatment_ok())],
            eff=lambda c: [(treatment_ok(), True)],
        )
        self.action(
            "flush_network",
            {"c": company, "p": place},
            pre=lambda c, p: [treatment_ok(), Not(safe(p))],
            eff=lambda c, p: [(safe(p), True)],
        )
        self.action(
            "repair_main",
            {"c": company, "p": place},
            pre=lambda c, p: [Not(supply_ok(p))],
            eff=lambda c, p: [(supply_ok(p), True)],
        )
        self.action(
            "bring_bottled_water",
            {"g": agency, "p": place},
            pre=lambda g, p: [Not(alt_water(p)), Not(safe(p))],
            eff=lambda g, p: [(alt_water(p), True)],
        )
        self.action(
            "evacuate",
            {"g": agency, "p": place},
            pre=lambda g, p: [Not(supply_ok(p)), Not(alt_water(p)), Not(evacuated(p))],
            eff=lambda g, p: [(evacuated(p), True)],
        )
