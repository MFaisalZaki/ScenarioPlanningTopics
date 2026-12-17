"""
Pandemic (NRR 2026, risk 56: a "disease X" pandemic, catastrophic impact,
5-25%).

The register's spotlight: a novel pathogen spreads quickly because nobody is
immune; the reasonable worst case assumes up to half the population falls
ill, and health and social care face greatly increased demand for years.

    happenings   emergence             a novel pathogen starts to spread
                 hospital_surge        high transmission overwhelms hospitals
    actors       the health security agency detects the pathogen and
                 develops a vaccine; the government imposes restrictions,
                 which cut transmission and close the economy, and lifts
                 them; the NHS opens surge capacity and vaccinates
"""

from unified_planning.shortcuts import Not

from nrr_topics.topic import RiskTopic


class Pandemic(RiskTopic):
    key = "pandemic"
    nrr = "56"
    title = "Pandemic (disease X)"
    happenings = ("emergence", "hospital_surge")

    def build(self, problem):
        agency = self.type("agency")
        spreading = self.fluent("spreading")
        transmission_high = self.fluent("transmission_high")
        detected = self.fluent("detected")
        overwhelmed = self.fluent("hospitals_overwhelmed")
        restrictions = self.fluent("restrictions")
        economy_open = self.fluent("economy_open")
        vaccine_ready = self.fluent("vaccine_ready")

        self.action(
            "emergence",
            {},
            pre=lambda: [Not(spreading())],
            eff=lambda: [(spreading(), True), (transmission_high(), True)],
        )
        self.action(
            "hospital_surge",
            {},
            pre=lambda: [transmission_high(), Not(overwhelmed())],
            eff=lambda: [(overwhelmed(), True)],
        )
        self.action(
            "detect_pathogen",
            {"g": agency},
            pre=lambda g: [spreading(), Not(detected())],
            eff=lambda g: [(detected(), True)],
        )
        self.action(
            "impose_restrictions",
            {"g": agency},
            pre=lambda g: [detected(), Not(restrictions())],
            eff=lambda g: [
                (restrictions(), True),
                (economy_open(), False),
                (transmission_high(), False),
            ],
        )
        self.action(
            "lift_restrictions",
            {"g": agency},
            pre=lambda g: [restrictions()],
            eff=lambda g: [
                (restrictions(), False),
                (economy_open(), True),
                (transmission_high(), True, spreading()),
            ],
        )
        self.action(
            "develop_vaccine",
            {"g": agency},
            pre=lambda g: [detected(), Not(vaccine_ready())],
            eff=lambda g: [(vaccine_ready(), True)],
        )
        self.action(
            "vaccinate",
            {"g": agency},
            pre=lambda g: [vaccine_ready(), spreading()],
            eff=lambda g: [(spreading(), False), (transmission_high(), False)],
        )
        self.action(
            "open_surge_capacity",
            {"g": agency},
            pre=lambda g: [overwhelmed()],
            eff=lambda g: [(overwhelmed(), False)],
        )
