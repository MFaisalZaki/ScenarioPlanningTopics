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

A works feeds supply zones through their service reservoirs; a site (a
hospital, a school) lies in a zone and has an operator. Water can be off
(`supply_ok`), unsafe (`safe`), or both, and what the taps really carry is
not known until someone tests it (`tested`).

    happenings   works_fails           a treatment works stops (accident)
                 reservoir_drains(z)   with the works stopped, a zone's
                                       service reservoir empties
                 main_burst(z)         a trunk main bursts, and the zone is off
                 contamination(z)      a stopped works or a main without
                                       pressure lets unsafe water in; while the
                                       intruder holds the controls, it is a
                                       chemical
                 people_fall_ill(z)    those still drinking it fall ill
                 site_runs_dry(s)      a site's own tanks empty
    actors
      hostile group     phishes its way into the company's IT, then attacks the
                        control systems (OT): treatment and sewage pumping stop
      NCSC              warns the company of an intruder and helps it recover
      water company     before: hardens its access.
                        cyber: isolates its OT, which costs it the crews that
                        then run the works by hand; rebuilds the controls.
                        supply: restarts the works, mends and refills a zone, or
                        rezones water from a linked zone, with whatever is in it,
                        but never from a zone it knows to be unsafe.
                        quality: samples, issues a boil-water notice or, for a
                        chemical, a do-not-use notice (which leaves people
                        without water), flushes, and samples again before it
                        lifts the notice.
                        relief, its duty under the Security and Emergency
                        Measures Direction (SEMD): bottled-water stations, and
                        tankers for priority sites, until either runs out; it
                        then asks for mutual aid.
                        after: pays customers under the Guaranteed Standards
                        Scheme
      neighbour         another company, which lends its tankers, crews and
                        bottled water, once
      resilience forum  its strategic group (SCG) declares a major incident;
                        with works and controls down and bottled water gone, it
                        evacuates a zone, and brings its residents back once
                        the taps are
      government        sends troops to hand out water (military aid to the civil
                        authorities, MACA), when civil means have run out
      UKHSA             traces an illness to the water
      site operator     closes a dry hospital or school, and resumes its
                        services when the taps are back
      inspectorate      the Drinking Water Inspectorate (DWI) prosecutes the
                        supply of water unfit for human consumption
      Ofwat             opens an enforcement case over customers still unpaid
"""

from unified_planning.shortcuts import And, Not, Or, Variable

from nrr_topics.topic import RiskTopic


class WaterSupply(RiskTopic):
    key = "water_supply"
    nrr = "38"
    title = "Water infrastructure failure or loss of drinking water"
    happenings = (
        "works_fails",
        "reservoir_drains",
        "main_burst",
        "contamination",
        "people_fall_ill",
        "site_runs_dry",
    )

    def build(self, problem):
        company, neighbour = self.type("company"), self.type("neighbour")
        group, cyber = self.type("group"), self.type("cyber_agency")
        forum, government = self.type("forum"), self.type("government")
        health, operator = self.type("health_agency"), self.type("site_operator")
        inspectorate, regulator = (
            self.type("inspectorate"),
            self.type("economic_regulator"),
        )
        zone, site = self.type("zone"), self.type("site")

        # the map
        linked = self.fluent("linked", a=zone, b=zone)
        in_zone = self.fluent("in_zone", s=site, z=zone)
        operates = self.fluent("operates", o=operator, s=site)
        # the works and its control systems
        treatment_ok = self.fluent("treatment_ok")
        controls_ok = self.fluent("controls_ok")
        # sewage pumping, on the same controls: an outcome, not a condition
        wastewater_ok = self.fluent("wastewater_ok")
        hardened = self.fluent("hardened")
        foothold = self.fluent("foothold")
        ncsc_engaged = self.fluent("ncsc_engaged")
        ot_isolated = self.fluent("ot_isolated")
        # what the company has to hand
        crews_free = self.fluent("crews_free")
        tankers_free = self.fluent("tankers_free")
        bottled_stock = self.fluent("bottled_stock")
        aid_asked = self.fluent("aid_asked")
        aid_to_spare = self.fluent("aid_to_spare", n=neighbour)
        # a zone's water
        supply_ok = self.fluent("supply_ok", z=zone)
        safe = self.fluent("safe", z=zone)
        chemical = self.fluent("chemical", z=zone)
        tested = self.fluent("tested", z=zone)
        boil_notice = self.fluent("boil_notice", z=zone)
        do_not_use = self.fluent("do_not_use", z=zone)
        # its people
        exposed = self.fluent("exposed", z=zone)
        ill = self.fluent("ill", z=zone)
        without_water = self.fluent("without_water", z=zone)
        alt_water = self.fluent("alt_water", z=zone)
        evacuated = self.fluent("evacuated", z=zone)
        # its sites
        site_open = self.fluent("site_open", s=site)
        site_dry = self.fluent("site_dry", s=site)
        tankered = self.fluent("tankered", s=site)
        # the wider response, and the reckoning
        major_incident = self.fluent("major_incident")
        owed = self.fluent("owed", z=zone)
        trust = self.fluent("trust")
        enforcement = self.fluent("enforcement")
        prosecuted = self.fluent("prosecuted")

        def noticed(z):
            return Or(boil_notice(z), do_not_use(z))

        def unusable(z):
            return Or(Not(supply_ok(z)), do_not_use(z))

        def unprotected(z, chemical_in):
            """People are there to drink it, and no notice in force covers this
            water: boiling leaves a chemical."""
            return And(
                Not(evacuated(z)),
                Not(do_not_use(z)),
                Or(Not(boil_notice(z)), chemical_in),
            )

        def tampered():
            """The intruder still reaches the chemical dosing."""
            return And(Not(controls_ok()), Not(ot_isolated()))

        def supply_lost(z):
            return [
                (supply_ok(z), False),
                (exposed(z), False),
                (owed(z), True),
                (without_water(z), True, Not(Or(alt_water(z), evacuated(z)))),
            ]

        # --- the world's moves ---------------------------------------------------

        self.action(
            "works_fails",
            {},
            pre=lambda: [treatment_ok()],
            eff=lambda: [(treatment_ok(), False)],
        )
        self.action(
            "reservoir_drains",
            {"z": zone},
            pre=lambda z: [Not(treatment_ok()), supply_ok(z)],
            eff=supply_lost,
        )
        self.action(
            "main_burst",
            {"z": zone},
            # with the works stopped, `reservoir_drains` is what empties a zone
            pre=lambda z: [treatment_ok(), supply_ok(z)],
            eff=supply_lost,
        )
        self.action(
            "contamination",
            {"z": zone},
            pre=lambda z: [Or(Not(treatment_ok()), Not(supply_ok(z))), safe(z)],
            eff=lambda z: [
                (safe(z), False),
                (tested(z), False),
                (chemical(z), True, tampered()),
                (exposed(z), True, And(supply_ok(z), unprotected(z, tampered()))),
            ],
        )
        self.action(
            "people_fall_ill",
            {"z": zone},
            pre=lambda z: [exposed(z), Not(ill(z))],
            eff=lambda z: [(ill(z), True), (trust(), False)],
        )
        self.action(
            "site_runs_dry",
            {"s": site, "z": zone},
            pre=lambda s, z: [
                in_zone(s, z),
                unusable(z),
                site_open(s),
                Not(site_dry(s)),
                Not(tankered(s)),
            ],
            eff=lambda s, z: [(site_dry(s), True)],
        )

        # --- the attack, and the defence of the control systems ------------------

        self.action(
            "phish_staff",
            {"x": group, "c": company},
            pre=lambda x, c: [Not(foothold()), Not(hardened())],
            eff=lambda x, c: [(foothold(), True)],
        )
        self.action(
            "attack_controls",
            {"x": group, "c": company},
            pre=lambda x, c: [
                foothold(),
                Not(ot_isolated()),
                controls_ok(),
                treatment_ok(),
            ],
            eff=lambda x, c: [
                (controls_ok(), False),
                (treatment_ok(), False),
                (wastewater_ok(), False),
            ],
        )
        self.action(
            "harden_access",
            {"c": company},
            pre=lambda c: [Not(hardened()), Not(foothold())],
            eff=lambda c: [(hardened(), True)],
        )
        self.action(
            "support_company",
            {"n": cyber, "c": company},
            pre=lambda n, c: [foothold(), Not(ncsc_engaged())],
            eff=lambda n, c: [(ncsc_engaged(), True)],
        )
        self.action(
            "isolate_ot",
            {"c": company},
            # an intruder is known of from a warning, or once the controls fail
            pre=lambda c: [
                foothold(),
                Not(ot_isolated()),
                Or(ncsc_engaged(), Not(controls_ok())),
            ],
            # a works still running is staffed round the clock from here on
            eff=lambda c: [
                (ot_isolated(), True),
                (crews_free(), False, treatment_ok()),
            ],
        )
        self.action(
            "run_manually",
            {"c": company},
            pre=lambda c: [
                Not(treatment_ok()),
                Not(controls_ok()),
                ot_isolated(),
                crews_free(),
            ],
            eff=lambda c: [(treatment_ok(), True), (crews_free(), False)],
        )
        self.action(
            "rebuild_controls",
            {"c": company},
            pre=lambda c: [ot_isolated(), foothold(), ncsc_engaged()],
            eff=lambda c: [
                (foothold(), False),
                (controls_ok(), True),
                (wastewater_ok(), True),
                (ot_isolated(), False),
                (ncsc_engaged(), False),
                (crews_free(), True),
            ],
        )

        # --- getting water back --------------------------------------------------

        def supply_back(z):
            return [
                (supply_ok(z), True),
                (without_water(z), False, Not(do_not_use(z))),
                # the stations stand down
                (alt_water(z), False, Not(do_not_use(z))),
            ]

        self.action(
            "restart_works",
            {"c": company},
            pre=lambda c: [Not(treatment_ok()), controls_ok()],
            eff=lambda c: [(treatment_ok(), True)],
        )
        restore = self.action(
            "restore_zone",
            {"c": company, "z": zone},
            pre=lambda c, z: [Not(supply_ok(z)), treatment_ok(), crews_free()],
            eff=lambda c, z: (
                supply_back(z)
                + [(exposed(z), True, And(Not(safe(z)), unprotected(z, chemical(z))))]
            ),
        )
        rezone = self.action(
            "rezone",
            {"c": company, "a": zone, "b": zone},
            pre=lambda c, a, b: [
                linked(a, b),
                supply_ok(a),
                Not(supply_ok(b)),
                # never from a zone known to be unsafe
                Not(noticed(a)),
                Or(safe(a), Not(tested(a))),
            ],
            # the water comes as it is: unsafe there, unknown, is unsafe here
            eff=lambda c, a, b: (
                supply_back(b)
                + [
                    (safe(b), False, Not(safe(a))),
                    (tested(b), False, Not(safe(a))),
                    (chemical(b), True, chemical(a)),
                    (
                        exposed(b),
                        True,
                        And(
                            Or(Not(safe(a)), Not(safe(b))),
                            unprotected(b, Or(chemical(a), chemical(b))),
                        ),
                    ),
                ]
            ),
        )

        # the tankers leave a site once its taps are back
        served = Variable("served", site)
        for action, z in ((restore, "z"), (rezone, "b")):
            z = action.parameter(z)
            action.add_effect(
                tankered(served),
                False,
                And(in_zone(served, z), Not(do_not_use(z))),
                forall=[served],
            )

        # --- making it safe ------------------------------------------------------

        self.action(
            "sample_water",
            {"c": company, "z": zone},
            pre=lambda c, z: [Not(tested(z)), Or(Not(safe(z)), noticed(z))],
            eff=lambda c, z: [(tested(z), True)],
        )
        self.action(
            "trace_illness",
            {"u": health, "z": zone},
            pre=lambda u, z: [ill(z), Not(safe(z)), Not(tested(z))],
            eff=lambda u, z: [(tested(z), True)],
        )
        self.action(
            "issue_boil_notice",
            {"c": company, "z": zone},
            pre=lambda c, z: [
                tested(z),
                Not(safe(z)),
                Not(chemical(z)),  # boiling does not remove a chemical
                Not(noticed(z)),
            ],
            eff=lambda c, z: [
                (boil_notice(z), True),
                (exposed(z), False),
                (owed(z), True),
            ],
        )
        self.action(
            "issue_do_not_use",
            {"c": company, "z": zone},
            pre=lambda c, z: [tested(z), chemical(z), Not(do_not_use(z))],
            eff=lambda c, z: [
                (do_not_use(z), True),
                (boil_notice(z), False),
                (exposed(z), False),
                (owed(z), True),
                (trust(), False),
                (without_water(z), True, Not(Or(alt_water(z), evacuated(z)))),
            ],
        )
        self.action(
            "flush_network",
            {"c": company, "z": zone},
            pre=lambda c, z: [
                Not(safe(z)),
                noticed(z),
                treatment_ok(),
                supply_ok(z),
            ],
            eff=lambda c, z: [
                (safe(z), True),
                (chemical(z), False),
                (tested(z), False),
            ],
        )
        self.action(
            "lift_notice",
            {"c": company, "z": zone},
            pre=lambda c, z: [noticed(z), tested(z), safe(z)],
            eff=lambda c, z: [
                (boil_notice(z), False),
                (do_not_use(z), False),
                (without_water(z), False, supply_ok(z)),
                (alt_water(z), False, supply_ok(z)),
            ],
        )

        # --- relief --------------------------------------------------------------

        self.action(
            "open_bottled_stations",
            {"c": company, "z": zone},
            pre=lambda c, z: [without_water(z), bottled_stock()],
            eff=lambda c, z: [
                (alt_water(z), True),
                (without_water(z), False),
                (bottled_stock(), False),
            ],
        )
        self.action(
            "tanker_to_site",
            {"c": company, "s": site, "z": zone},
            pre=lambda c, s, z: [
                in_zone(s, z),
                unusable(z),
                site_dry(s),
                tankers_free(),
            ],
            eff=lambda c, s, z: [
                (tankered(s), True),
                (site_dry(s), False),
                (tankers_free(), False),
            ],
        )
        self.action(
            "ask_mutual_aid",
            {"c": company, "n": neighbour},
            pre=lambda c, n: [
                Not(aid_asked()),
                Or(Not(tankers_free()), Not(crews_free()), Not(bottled_stock())),
            ],
            eff=lambda c, n: [(aid_asked(), True)],
        )
        self.action(
            "lend_aid",
            {"n": neighbour, "c": company},
            pre=lambda n, c: [aid_asked(), aid_to_spare(n)],
            eff=lambda n, c: [
                (aid_to_spare(n), False),
                (tankers_free(), True),
                (crews_free(), True),
                (bottled_stock(), True),
            ],
        )
        self.action(
            "declare_major_incident",
            {"f": forum, "z": zone},
            pre=lambda f, z: [without_water(z), Not(major_incident())],
            eff=lambda f, z: [(major_incident(), True)],
        )
        self.action(
            "send_troops",
            {"g": government, "f": forum, "z": zone},
            pre=lambda g, f, z: [
                major_incident(),
                without_water(z),
                Not(bottled_stock()),
            ],
            eff=lambda g, f, z: [(alt_water(z), True), (without_water(z), False)],
        )
        self.action(
            "evacuate",
            {"f": forum, "z": zone},
            pre=lambda f, z: [
                major_incident(),
                without_water(z),
                # only while the works has no way back soon: a burst main is
                # mended, and a works with its controls is restarted
                Not(treatment_ok()),
                Not(controls_ok()),
                Not(bottled_stock()),
                Not(evacuated(z)),
            ],
            eff=lambda f, z: [(evacuated(z), True), (without_water(z), False)],
        )
        # nobody is brought back to taps that are dry or under a notice
        self.action(
            "bring_residents_back",
            {"f": forum, "z": zone},
            pre=lambda f, z: [evacuated(z), supply_ok(z), Not(noticed(z))],
            eff=lambda f, z: [(evacuated(z), False)],
        )
        self.action(
            "close_site",
            {"o": operator, "s": site, "z": zone},
            pre=lambda o, s, z: [
                operates(o, s),
                in_zone(s, z),
                unusable(z),
                site_open(s),
                site_dry(s),
            ],
            eff=lambda o, s, z: [(site_open(s), False), (site_dry(s), False)],
        )
        self.action(
            "resume_services",
            {"o": operator, "s": site, "z": zone},
            pre=lambda o, s, z: [
                operates(o, s),
                in_zone(s, z),
                supply_ok(z),
                Not(do_not_use(z)),
                Or(Not(site_open(s)), site_dry(s)),
            ],
            eff=lambda o, s, z: [(site_open(s), True), (site_dry(s), False)],
        )

        # --- the reckoning -------------------------------------------------------

        self.action(
            "pay_compensation",
            {"c": company, "z": zone},
            pre=lambda c, z: [owed(z), supply_ok(z), Not(noticed(z))],
            # money does not win back people the water made ill
            eff=lambda c, z: [(owed(z), False), (trust(), True, Not(ill(z)))],
        )
        self.action(
            "open_enforcement",
            {"r": regulator, "c": company, "z": zone},
            pre=lambda r, c, z: [
                owed(z),
                supply_ok(z),
                Not(noticed(z)),
                Not(enforcement()),
            ],
            eff=lambda r, c, z: [(enforcement(), True), (trust(), False)],
        )
        self.action(
            "prosecute",
            {"d": inspectorate, "c": company, "z": zone},
            # a case follows once the source is known and people are protected
            pre=lambda d, c, z: [
                ill(z),
                tested(z),
                Not(exposed(z)),
                Not(prosecuted()),
            ],
            eff=lambda d, c, z: [(prosecuted(), True), (trust(), False)],
        )
