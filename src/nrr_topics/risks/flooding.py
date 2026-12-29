"""
Major river flooding (NRR 2026, risk 53b: fluvial flooding, significant
impact, 1-5%).

The register's spotlight: around 6.3 million properties in England are at
risk of flooding. The reasonable worst case for river flooding is an event
lasting two weeks in a large urban area, with electricity and
telecommunications lost for several weeks; age, mobility and income decide
who can evacuate or protect a property.

    happenings   heavy_rain            the river rises; more rain, on ground
                                       already soaked, takes it to a record
                                       level that temporary barriers don't hold
                 overtopping(a)        an undefended area floods: homes are
                                       wrecked, the water is foul, and whoever
                                       has not got out is trapped
                 substation_floods(a)  a flooded area loses power, and the
                                       substation's equipment with it
                 phones_fail(a)        without power the masts' batteries run
                                       flat: no warnings, no calls for help
                 looting(a)            emptied streets are burgled
                 river_falls           the river recedes, and warnings are withdrawn
    actors       the Environment Agency (EA) puts out a flood alert (be
                 prepared), warnings (act now) and severe warnings (danger to
                 life); it has one set of temporary barriers to place, and can
                 fill a flood storage reservoir, once, to take the top off a
                 record peak; it pumps out when the river is down
                 the police chair the strategic coordinating group (SCG):
                 they declare a major incident, evacuate (while the roads are
                 open), cordon off empty streets and ask ministers for
                 military aid (MACA), which they send to one area
                 the fire and rescue service brings trapped people out by
                 boat; its crews manage one area, then need mutual aid
                 the council opens a rest centre and cleans up, both on its
                 own money until ministers help; it checks on vulnerable
                 residents, whom an evacuation otherwise leaves behind, brings
                 people home, and as lead local flood authority investigates
                 the flood (Flood and Water Management Act 2010, section 19)
                 the distribution network operator (DNO) can switch a
                 substation off before the water gets to it: the area goes
                 dark, but the equipment survives. It has one set of mobile
                 generators, free again once the area is back on the
                 grid; a flooded substation has to be rebuilt
                 the hospital trust moves its patients when a flood or a power
                 cut puts them at risk, which closes the hospital until
                 the area is clean, dry and back on power
                 ministers grant military aid, meant as a last resort, or
                 decline it, which sends the responders back to mutual aid;
                 they can activate the Bellwin scheme, which refunds a
                 council's immediate costs above a threshold
                 insurers pay for the repair of wrecked homes
"""

from unified_planning.shortcuts import And, Not, Or, Variable

from nrr_topics.topic import RiskTopic


class Flooding(RiskTopic):
    key = "flooding"
    nrr = "53b"
    title = "Fluvial flooding"
    happenings = (
        "heavy_rain",
        "overtopping",
        "substation_floods",
        "phones_fail",
        "looting",
        "river_falls",
    )

    def build(self, problem):
        self.water()
        self.warning_and_defence()
        self.incident()
        self.utilities()
        self.recovery()

    def water(self):
        """The facts of the flood, and the world's moves."""
        area = self.type("area")
        ground_saturated = self.fluent("ground_saturated")
        river_high = self.river_high = self.fluent("river_high")
        river_record = self.river_record = self.fluent("river_record")
        self.ground_saturated = ground_saturated
        alerted = self.alerted = self.fluent("alerted")
        protected = self.protected = self.fluent("protected", a=area)
        # shored up by troops, who hold the line even at a record level
        reinforced = self.reinforced = self.fluent("reinforced", a=area)
        flooded = self.flooded = self.fluent("flooded", a=area)
        # it flooded in this event, whether or not the water is still there
        was_flooded = self.was_flooded = self.fluent("was_flooded", a=area)
        contaminated = self.contaminated = self.fluent("contaminated", a=area)
        homes_wrecked = self.homes_wrecked = self.fluent("homes_wrecked", a=area)
        evacuated = self.evacuated = self.fluent("evacuated", a=area)
        # residents who cannot leave or cope unaided, and have had no help yet
        waiting = self.waiting = self.fluent("vulnerable_waiting", a=area)
        trapped = self.trapped = self.fluent("trapped", a=area)
        cordoned = self.cordoned = self.fluent("cordoned", a=area)
        looted = self.looted = self.fluent("looted", a=area)
        power_on = self.power_on = self.fluent("power_on", a=area)
        damaged = self.damaged = self.fluent("substation_damaged", a=area)
        on_generators = self.on_generators = self.fluent("on_generators", a=area)
        self.generators_free = self.fluent("generators_free")
        phones_up = self.phones_up = self.fluent("phones_up", a=area)
        hospital_open = self.hospital_open = self.fluent("hospital_open", a=area)
        at_risk = self.at_risk = self.fluent("patients_at_risk", a=area)

        self.action(
            "heavy_rain",
            {},
            pre=lambda: [Not(river_record())],
            eff=lambda: [
                (river_high(), True),
                (river_record(), True, ground_saturated()),
                (ground_saturated(), True),
            ],
        )
        self.action(
            "overtopping",
            {"a": area},
            pre=lambda a: [
                river_high(),
                Not(flooded(a)),
                Or(Not(protected(a)), And(river_record(), Not(reinforced(a)))),
            ],
            eff=lambda a: [
                (flooded(a), True),
                (was_flooded(a), True),
                (alerted(), True),
                (protected(a), False),
                (contaminated(a), True),
                (homes_wrecked(a), True),
                # an evacuation leaves behind those still waiting for help
                (trapped(a), True, Or(Not(evacuated(a)), waiting(a))),
                (at_risk(a), True, hospital_open(a)),
            ],
        )
        self.action(
            "substation_floods",
            {"a": area},
            pre=lambda a: [flooded(a), power_on(a)],
            # an area on generators loses those: its substation is off already
            eff=lambda a: (
                [
                    (damaged(a), True, Not(on_generators(a))),
                    (on_generators(a), False),
                ]
                + self.power_cut(a)
            ),
        )
        self.action(
            "phones_fail",
            {"a": area},
            pre=lambda a: [Not(power_on(a)), phones_up(a)],
            eff=lambda a: [
                (phones_up(a), False),
                # nor can anyone left at home call for help
                (waiting(a), True, Not(evacuated(a))),
            ],
        )
        self.action(
            "looting",
            {"a": area},
            pre=lambda a: [evacuated(a), Not(cordoned(a)), Not(looted(a))],
            eff=lambda a: [(looted(a), True)],
        )
        self.falls = self.action(
            "river_falls",
            {},
            pre=lambda: [river_high()],
            eff=lambda: [(river_high(), False), (river_record(), False)],
        )

    def power_cut(self, a):
        """What goes with the power: a hospital's patients are at risk."""
        return [
            (self.power_on(a), False),
            (self.at_risk(a), True, self.hospital_open(a)),
        ]

    def power_back(self, a):
        """What comes back with the power."""
        return [
            (self.power_on(a), True),
            (self.phones_up(a), True),
            (self.at_risk(a), False),
        ]

    def back_on_grid(self, a):
        """Power from the network again, which frees the generators."""
        return self.power_back(a) + [
            (self.generators_free(), True, self.on_generators(a)),
            (self.on_generators(a), False),
        ]

    def warning_and_defence(self):
        """The Environment Agency."""
        agency, area = self.type("agency"), self.type("area")
        river_high, river_record = self.river_high, self.river_record
        flooded, protected, phones_up = self.flooded, self.protected, self.phones_up
        alerted = self.alerted
        warned = self.warned = self.fluent("warned", a=area)
        severe = self.severe = self.fluent("severe_warned", a=area)
        barriers_in_store = self.fluent("barriers_in_store")
        # warnings are withdrawn as the river falls; a new peak needs new ones
        told = Variable("told", area)
        self.falls.add_effect(warned(told), False, forall=[told])
        self.falls.add_effect(severe(told), False, forall=[told])
        storage_full = self.fluent("storage_full")

        self.action(
            "issue_flood_alert",
            {"g": agency},
            pre=lambda g: [
                Or(self.ground_saturated(), river_high()),
                Not(alerted()),
            ],
            eff=lambda g: [(alerted(), True)],
        )
        self.action(
            "issue_warning",
            {"g": agency, "a": area},
            # warnings go out by phone, text and the web
            pre=lambda g, a: [
                river_high(),
                phones_up(a),
                Not(flooded(a)),
                Not(warned(a)),
            ],
            # it supersedes an alert; some of those told to act need help to
            eff=lambda g, a: [
                (warned(a), True),
                (alerted(), True),
                (self.waiting(a), True, Not(self.evacuated(a))),
            ],
        )
        self.action(
            "issue_severe_warning",
            {"g": agency, "a": area},
            pre=lambda g, a: [
                warned(a),
                river_high(),
                Or(river_record(), flooded(a)),
                phones_up(a),
                Not(severe(a)),
            ],
            eff=lambda g, a: [(severe(a), True)],
        )
        self.action(
            "deploy_barriers",
            {"g": agency, "a": area},
            pre=lambda g, a: [
                Or(alerted(), warned(a)),
                river_high(),
                Not(river_record()),
                barriers_in_store(),
                Not(flooded(a)),
                Not(protected(a)),
            ],
            eff=lambda g, a: [(protected(a), True), (barriers_in_store(), False)],
        )
        self.action(
            "fill_flood_storage",
            {"g": agency},
            pre=lambda g: [river_record(), Not(storage_full())],
            eff=lambda g: [(river_record(), False), (storage_full(), True)],
        )
        self.action(
            "pump_out",
            {"g": agency, "a": area},
            pre=lambda g, a: [flooded(a), Not(river_high()), Not(self.trapped(a))],
            eff=lambda g, a: [
                (flooded(a), False),
                (self.at_risk(a), False, self.power_on(a)),
            ],
        )

    def incident(self):
        """The police, the fire service and ministers; the council's shelter."""
        area = self.type("area")
        police, fire = self.type("police_force"), self.type("fire_service")
        council, department = self.type("council"), self.type("department")
        flooded, evacuated, waiting = self.flooded, self.evacuated, self.waiting
        trapped, power_on = self.trapped, self.power_on
        major_incident = self.fluent("major_incident")
        rest_centre_open = self.fluent("rest_centre_open")
        self.overspent = self.fluent("council_overspent")
        crews_free = self.fluent("crews_free")
        aid_requested = self.fluent("aid_requested")
        aid_declined = self.fluent("aid_declined")
        troops_free = self.fluent("troops_free")

        self.action(
            "declare_major_incident",
            {"p": police, "a": area},
            pre=lambda p, a: [
                Or(self.severe(a), flooded(a), Not(power_on(a))),
                Not(major_incident()),
            ],
            eff=lambda p, a: [(major_incident(), True)],
        )
        self.action(
            "open_rest_centre",
            {"c": council},
            pre=lambda c: [major_incident(), Not(rest_centre_open())],
            eff=lambda c: [(rest_centre_open(), True), (self.overspent(), True)],
        )
        self.action(
            "evacuate",
            {"p": police, "a": area},
            # once the roads are under water it takes a boat (rescue_by_boat)
            pre=lambda p, a: [
                rest_centre_open(),
                Or(And(self.severe(a), self.river_high()), Not(power_on(a))),
                Not(flooded(a)),
                Not(evacuated(a)),
            ],
            eff=lambda p, a: [(evacuated(a), True)],
        )
        self.action(
            "check_on_vulnerable",
            {"c": council, "a": area},
            # door to door, so it reaches those the phones don't
            pre=lambda c, a: [waiting(a), Not(trapped(a))],
            eff=lambda c, a: [(waiting(a), False)],
        )
        self.action(
            "rescue_by_boat",
            {"f": fire, "a": area},
            pre=lambda f, a: [trapped(a), crews_free()],
            eff=lambda f, a: [
                (trapped(a), False),
                (evacuated(a), True),
                (waiting(a), False),
                (crews_free(), False),
            ],
        )
        self.action(
            "call_in_mutual_aid",
            {"f": fire},
            pre=lambda f: [
                Or(major_incident(), aid_declined()),
                Not(crews_free()),
            ],
            eff=lambda f: [(crews_free(), True)],
        )
        self.action(
            "cordon_off",
            {"p": police, "a": area},
            pre=lambda p, a: [
                Or(evacuated(a), self.looted(a)),
                Not(self.cordoned(a)),
            ],
            eff=lambda p, a: [(self.cordoned(a), True)],
        )
        self.action(
            "request_military_aid",
            {"p": police, "d": department},
            pre=lambda p, d: [
                major_incident(),
                Or(self.river_record(), Not(crews_free())),
                Not(aid_requested()),
                Not(aid_declined()),
                Not(troops_free()),
            ],
            eff=lambda p, d: [(aid_requested(), True)],
        )
        self.action(
            "grant_military_aid",
            {"d": department, "p": police},
            pre=lambda d, p: [aid_requested()],
            eff=lambda d, p: [(troops_free(), True), (aid_requested(), False)],
        )
        self.action(
            "decline_military_aid",
            {"d": department, "p": police},
            pre=lambda d, p: [aid_requested()],
            eff=lambda d, p: [(aid_declined(), True), (aid_requested(), False)],
        )
        self.action(
            "send_troops_to_defences",
            {"p": police, "a": area},
            pre=lambda p, a: [
                troops_free(),
                self.river_high(),
                Not(flooded(a)),
                Not(self.reinforced(a)),
            ],
            eff=lambda p, a: [
                (self.protected(a), True),
                (self.reinforced(a), True),
                (troops_free(), False),
            ],
        )

    def utilities(self):
        """The network operator and the hospital trust."""
        area = self.type("area")
        operator, trust = self.type("operator"), self.type("hospital_trust")
        power_on, damaged, flooded = self.power_on, self.damaged, self.flooded
        patients_moved = self.fluent("patients_moved", a=area)
        on_generators = self.on_generators
        generators_free = self.generators_free

        self.action(
            "switch_off_substation",
            {"o": operator, "a": area},
            pre=lambda o, a: [
                power_on(a),
                Not(damaged(a)),
                Not(on_generators(a)),
                Or(And(self.warned(a), self.river_high()), flooded(a)),
            ],
            eff=lambda o, a: self.power_cut(a),
        )
        self.action(
            "connect_generators",
            {"o": operator, "a": area},
            pre=lambda o, a: [Not(power_on(a)), generators_free(), Not(flooded(a))],
            eff=lambda o, a: (
                [(generators_free(), False), (on_generators(a), True)]
                + self.power_back(a)
            ),
        )
        self.action(
            "restore_power",
            {"o": operator, "a": area},
            pre=lambda o, a: [
                Or(Not(power_on(a)), on_generators(a)),
                Not(damaged(a)),
                Not(flooded(a)),
                Not(self.river_high()),
            ],
            eff=lambda o, a: self.back_on_grid(a),
        )
        self.action(
            "rebuild_substation",
            {"o": operator, "a": area},
            pre=lambda o, a: [damaged(a), Not(flooded(a)), Not(self.river_high())],
            eff=lambda o, a: [(damaged(a), False)] + self.back_on_grid(a),
        )
        self.action(
            "move_patients",
            {"h": trust, "a": area},
            pre=lambda h, a: [self.at_risk(a), self.hospital_open(a)],
            eff=lambda h, a: [
                (self.at_risk(a), False),
                (self.hospital_open(a), False),
                (patients_moved(a), True),
            ],
        )
        self.action(
            "reopen_hospital",
            {"h": trust, "a": area},
            pre=lambda h, a: [
                patients_moved(a),
                power_on(a),
                Not(flooded(a)),
                Not(self.contaminated(a)),
                Not(self.river_high()),
            ],
            eff=lambda h, a: [
                (self.hospital_open(a), True),
                (patients_moved(a), False),
            ],
        )

    def recovery(self):
        """The clean-up, the money and the inquiry."""
        area, council = self.type("area"), self.type("council")
        department, insurer = self.type("department"), self.type("insurer")
        flooded, contaminated = self.flooded, self.contaminated
        homes_wrecked, evacuated = self.homes_wrecked, self.evacuated
        overspent = self.overspent
        investigated = self.fluent("investigated", a=area)

        self.action(
            "clean_up",
            {"c": council, "a": area},
            pre=lambda c, a: [contaminated(a), Not(flooded(a))],
            eff=lambda c, a: [(contaminated(a), False), (overspent(), True)],
        )
        self.action(
            "pay_for_repairs",
            {"i": insurer, "a": area},
            pre=lambda i, a: [
                homes_wrecked(a),
                Not(contaminated(a)),
                Not(flooded(a)),
            ],
            eff=lambda i, a: [(homes_wrecked(a), False)],
        )
        self.action(
            "bring_residents_home",
            {"c": council, "a": area},
            pre=lambda c, a: [
                evacuated(a),
                Not(self.river_high()),
                Not(flooded(a)),
                Not(homes_wrecked(a)),
                self.power_on(a),
            ],
            eff=lambda c, a: [
                (evacuated(a), False),
                (self.cordoned(a), False),
                (self.looted(a), False),
            ],
        )
        self.action(
            "activate_bellwin",
            {"d": department, "c": council},
            pre=lambda d, c: [overspent()],
            eff=lambda d, c: [(overspent(), False)],
        )
        self.action(
            "investigate_flood",
            {"c": council, "a": area},
            pre=lambda c, a: [
                self.was_flooded(a),
                Not(flooded(a)),
                Not(self.river_high()),
                Not(investigated(a)),
            ],
            eff=lambda c, a: [(investigated(a), True)],
        )
