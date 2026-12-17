"""
National power outage (NRR 2026, risk 25a: catastrophic impact, 1-5%).

The register's spotlight: a total failure of the electricity network is
highly unlikely but possible, and would be sudden; consumers without backup
generators lose power at once, and water and sewage, fuel distribution and
communications fail in a rapid "domino effect". The 2026 edition draws on the
2025 cascading voltage surge that blacked out Spain and Portugal.

    happenings   voltage_surge         the grid trips nationally
                 service_fails(o)      an operator without power or backup
                                       loses its service (the cascade)
                 fuel_runs_out(o)      a backup generator stops
    actors       the system operator restores the grid (black start);
                 operators switch to backup; the government convenes COBR
                 and delivers fuel to restart an operator's generators
"""

from unified_planning.shortcuts import Not

from nrr_topics.topic import RiskTopic


class PowerOutage(RiskTopic):
    key = "power_outage"
    nrr = "25a"
    title = "National power outage"
    happenings = ("voltage_surge", "service_fails", "fuel_runs_out")

    def build(self, problem):
        operator, agency = self.type("operator"), self.type("agency")
        grid_up = self.fluent("grid_up")
        system_operator = self.fluent("system_operator", o=operator)
        service_up = self.fluent("service_up", o=operator)
        backup_on = self.fluent("backup_on", o=operator)
        cobr_active = self.fluent("cobr_active")

        self.action(
            "voltage_surge",
            {},
            pre=lambda: [grid_up()],
            eff=lambda: [(grid_up(), False)],
        )
        self.action(
            "service_fails",
            {"o": operator},
            pre=lambda o: [Not(grid_up()), Not(backup_on(o)), service_up(o)],
            eff=lambda o: [(service_up(o), False)],
        )
        self.action(
            "fuel_runs_out",
            {"o": operator},
            pre=lambda o: [Not(grid_up()), backup_on(o)],
            eff=lambda o: [(backup_on(o), False), (service_up(o), False)],
        )
        self.action(
            "black_start",
            {"o": operator},
            pre=lambda o: [system_operator(o), Not(grid_up())],
            eff=lambda o: [(grid_up(), True)],
        )
        self.action(
            "switch_to_backup",
            {"o": operator},
            pre=lambda o: [Not(grid_up()), Not(service_up(o)), Not(backup_on(o))],
            eff=lambda o: [(backup_on(o), True), (service_up(o), True)],
        )
        self.action(
            "convene_cobr",
            {"g": agency},
            pre=lambda g: [Not(grid_up()), Not(cobr_active())],
            eff=lambda g: [(cobr_active(), True)],
        )
        self.action(
            "deliver_fuel",
            {"g": agency, "o": operator},
            pre=lambda g, o: [
                cobr_active(),
                Not(grid_up()),
                Not(backup_on(o)),
                Not(service_up(o)),
            ],
            eff=lambda g, o: [(backup_on(o), True), (service_up(o), True)],
        )
