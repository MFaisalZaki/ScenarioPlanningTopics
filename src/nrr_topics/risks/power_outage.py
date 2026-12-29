"""
National power outage (NRR 2026, risk 25a: catastrophic impact, 1-5%).

The register's spotlight: a total failure of the electricity network is
highly unlikely but possible, and would be sudden; consumers without backup
generators lose power at once, and water and sewage, fuel distribution and
communications fail in a rapid "domino effect". The 2026 edition draws on the
2025 cascading voltage surge that blacked out Spain and Portugal. Restoration
follows the Electricity System Restoration Standard: a skeleton network from
black start stations, then demand picked up region by region.

    happenings   voltage_surge           plant trips on overvoltage: demand
                                         outruns generation, for seconds or
                                         for days
                 automatic_disconnection(r)  low-frequency relays cut a region
                                         off to save the grid, as on 9 August
                                         2019
                 margin_recovers         plant returns or the peak passes
                 grid_collapses          the shortage takes the national grid down
                 service_fails(o, r)     an operator without mains or backup
                                         loses its service (the cascade)
                 batteries_drain(o, r)   mobile masts last only as long as
                                         their batteries
                 fuel_runs_out(o, r)     standby generators burn the last fuel
                 sewage_overflows(o, r)  sewage pumps stand still
                 disorder_breaks_out(r)  a dark, uninformed region turns unruly
                 secondary_trip(r)       picking up a region brings a weak
                                         skeleton network down again, and all
                                         it feeds goes dark
    actors       the system operator (NESO) calls its reserve or orders demand
                 disconnected to save the grid, and clears the DNOs to
                 reconnect once the margin is back; after a collapse it black
                 starts a skeleton network, strengthens it and resynchronises
                 the grid; it reports to the regulator;
                 a distribution network operator (DNO) restores its region from
                 the skeleton network, or alone from local plant (a
                 distribution restoration zone, which stands without the
                 skeleton); it reconnects shed demand when cleared to; it
                 shares its Priority Services Register;
                 essential operators (water, mobile, hospital) fill their
                 tanks when warned, run standby generators and go back to mains
                 power; the water company brings in drinking water and cleans
                 up sewage;
                 the government convenes COBR, allocates fuel, orders rota
                 disconnections (the Electricity Supply Emergency Code, which
                 spares protected sites such as hospitals),
                 approves military aid, and informs the public by Emergency
                 Alert while the masts work, else by radio;
                 a local resilience forum forms a strategic coordinating group
                 (SCG), requests military aid, checks on vulnerable people and
                 polices disorder;
                 the regulator (Ofgem) investigates the outage
"""

from unified_planning.shortcuts import And, Forall, Not, Or, Variable

from nrr_topics.topic import RiskTopic


class PowerOutage(RiskTopic):
    key = "power_outage"
    nrr = "25a"
    title = "National power outage"
    happenings = (
        "voltage_surge",
        "automatic_disconnection",
        "margin_recovers",
        "grid_collapses",
        "service_fails",
        "batteries_drain",
        "fuel_runs_out",
        "sewage_overflows",
        "disorder_breaks_out",
        "secondary_trip",
    )

    def build(self, problem):
        system_operator = self.type("system_operator")
        network, operator = self.type("network"), self.type("operator")
        government, forum = self.type("government"), self.type("forum")
        regulator, region = self.type("regulator"), self.type("region")

        # who is where, and what an operator runs: fixed by the instance
        runs = self.fluent("runs", n=network, r=region)
        serves = self.fluent("serves", o=operator, r=region)
        covers = self.fluent("covers", f=forum, r=region)
        local_plant = self.fluent("local_plant", r=region)
        water = self.fluent("water", o=operator)
        mobile = self.fluent("mobile", o=operator)
        protected = self.fluent("protected", o=operator)

        # the electricity system
        grid_up = self.fluent("grid_up")
        generation_short = self.fluent("generation_short")
        margin_thin = self.fluent("margin_thin")
        reserve_used = self.fluent("reserve_used")
        shed = self.fluent("shed", r=region)
        on_rota = self.fluent("on_rota", r=region)
        cleared = self.fluent("cleared", r=region)
        skeleton_up = self.fluent("skeleton_up")
        skeleton_strong = self.fluent("skeleton_strong")
        restored = self.fluent("restored", r=region)
        zone_on = self.fluent("zone_on", r=region)
        has_collapsed = self.fluent("has_collapsed")
        demand_was_cut = self.fluent("demand_was_cut")
        # essential services
        service_up = self.fluent("service_up", o=operator)
        backup_on = self.fluent("backup_on", o=operator)
        fuelled = self.fluent("fuelled", o=operator)
        emergency_water = self.fluent("emergency_water", r=region)
        polluted = self.fluent("polluted", r=region)
        # the response
        cobr_active = self.fluent("cobr_active")
        public_informed = self.fluent("public_informed")
        scg_active = self.fluent("scg_active", f=forum)
        aid_requested = self.fluent("aid_requested", f=forum)
        military_aid = self.fluent("military_aid", f=forum)
        register_shared = self.fluent("register_shared", r=region)
        cared_for = self.fluent("cared_for", r=region)
        disorder = self.fluent("disorder", r=region)
        investigated = self.fluent("investigated", s=system_operator)
        report_published = self.fluent("report_published")

        # one flat Or each: the asp backend misses what a nested Or reads
        def blacked_out(r):
            """No mains power in the region, protected sites included."""
            unfed = And(Not(grid_up()), Not(restored(r)), Not(zone_on(r)))
            return [shed(r), unfed]

        def dark(r):
            """The region's homes have no mains power."""
            return Or(*blacked_out(r), on_rota(r))

        def cut_off(o, r):
            """The operator has no mains power in the region: a rota spares the
            sites on the Protected Sites List."""
            return Or(*blacked_out(r), And(on_rota(r), Not(protected(o))))

        # --- the world's moves ---------------------------------------------

        self.action(
            "voltage_surge",
            {},
            pre=lambda: [grid_up(), Not(generation_short())],
            eff=lambda: [(generation_short(), True), (margin_thin(), False)],
        )
        self.action(
            "automatic_disconnection",
            {"r": region},
            pre=lambda r: [grid_up(), generation_short(), Not(shed(r))],
            # a clearance given before this cut does not cover it
            eff=lambda r: [
                (shed(r), True),
                (cleared(r), False),
                (generation_short(), False),
                (margin_thin(), True),
                (demand_was_cut(), True),
            ],
        )
        self.action(
            "margin_recovers",
            {},
            pre=lambda: [grid_up(), margin_thin()],
            eff=lambda: [(margin_thin(), False)],
        )
        # one national collapse per scenario: `restored` counts from it
        collapse = self.action(
            "grid_collapses",
            {},
            pre=lambda: [grid_up(), generation_short(), Not(has_collapsed())],
            eff=lambda: [
                (grid_up(), False),
                (has_collapsed(), True),
                (margin_thin(), False),
            ],
        )
        lapsed = Variable("lapsed", region)
        collapse.add_effect(cleared(lapsed), False, forall=[lapsed])
        self.action(
            "service_fails",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                Not(mobile(o)),
                cut_off(o, r),
                Not(backup_on(o)),
                service_up(o),
            ],
            eff=lambda o, r: [(service_up(o), False)],
        )
        self.action(
            "batteries_drain",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                mobile(o),
                cut_off(o, r),
                Not(backup_on(o)),
                service_up(o),
            ],
            eff=lambda o, r: [(service_up(o), False)],
        )
        self.action(
            "fuel_runs_out",
            {"o": operator, "r": region},
            pre=lambda o, r: [serves(o, r), cut_off(o, r), backup_on(o)],
            eff=lambda o, r: [
                (backup_on(o), False),
                (fuelled(o), False),
                (service_up(o), False),
            ],
        )
        self.action(
            "sewage_overflows",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                water(o),
                Not(service_up(o)),
                Not(polluted(r)),
            ],
            eff=lambda o, r: [(polluted(r), True)],
        )
        self.action(
            "disorder_breaks_out",
            {"r": region},
            pre=lambda r: [
                Not(grid_up()),
                dark(r),
                Not(public_informed()),
                Not(disorder(r)),
            ],
            eff=lambda r: [(disorder(r), True)],
        )
        # the skeleton feeds every restored region; a zone stands on its own
        trip = self.action(
            "secondary_trip",
            {"r": region},
            pre=lambda r: [skeleton_up(), Not(skeleton_strong()), restored(r)],
            eff=lambda r: [
                (skeleton_up(), False),
                (generation_short(), True),
            ],
        )
        fed = Variable("fed", region)
        trip.add_effect(restored(fed), False, forall=[fed])

        # --- the system operator -------------------------------------------

        self.action(
            "call_reserve",
            {"s": system_operator},
            pre=lambda s: [
                grid_up(),
                Or(generation_short(), margin_thin()),
                Not(reserve_used()),
            ],
            eff=lambda s: [
                (reserve_used(), True),
                (generation_short(), False),
                (margin_thin(), False),
            ],
        )
        # cutting demand balances the grid only while it stays off: a thin margin
        self.action(
            "order_demand_control",
            {"s": system_operator, "n": network, "r": region},
            pre=lambda s, n, r: [
                runs(n, r),
                grid_up(),
                generation_short(),
                Not(shed(r)),
            ],
            eff=lambda s, n, r: [
                (shed(r), True),
                (cleared(r), False),
                (generation_short(), False),
                (margin_thin(), True),
                (demand_was_cut(), True),
            ],
        )
        self.action(
            "clear_reconnection",
            {"s": system_operator, "n": network, "r": region},
            pre=lambda s, n, r: [
                runs(n, r),
                grid_up(),
                Or(shed(r), on_rota(r)),
                Not(generation_short()),
                Not(margin_thin()),
                Not(cleared(r)),
            ],
            eff=lambda s, n, r: [(cleared(r), True)],
        )
        self.action(
            "black_start",
            {"s": system_operator},
            pre=lambda s: [Not(grid_up()), Not(skeleton_up()), generation_short()],
            eff=lambda s: [(skeleton_up(), True), (generation_short(), False)],
        )
        self.action(
            "strengthen_skeleton",
            {"s": system_operator},
            pre=lambda s: [skeleton_up(), Not(skeleton_strong())],
            eff=lambda s: [(skeleton_strong(), True)],
        )
        every = Variable("every", region)
        self.action(
            "resynchronise_grid",
            {"s": system_operator},
            pre=lambda s: [
                Not(grid_up()),
                skeleton_up(),
                skeleton_strong(),
                Forall(Or(restored(every), zone_on(every)), every),
            ],
            eff=lambda s: [
                (grid_up(), True),
                (skeleton_up(), False),
                (skeleton_strong(), False),
            ],
        )
        self.action(
            "publish_technical_report",
            {"s": system_operator, "a": regulator},
            pre=lambda s, a: [investigated(s), Not(report_published())],
            eff=lambda s, a: [(report_published(), True)],
        )

        # --- the distribution network operators ----------------------------

        self.action(
            "restore_region",
            {"n": network, "r": region},
            pre=lambda n, r: [
                runs(n, r),
                Not(grid_up()),
                skeleton_up(),
                Not(restored(r)),
                Not(zone_on(r)),
            ],
            eff=lambda n, r: [
                (restored(r), True),
                (shed(r), False),
                (on_rota(r), False),
                (cleared(r), False),
            ],
        )
        self.action(
            "start_restoration_zone",
            {"n": network, "r": region},
            pre=lambda n, r: [
                runs(n, r),
                local_plant(r),
                Not(grid_up()),
                Not(skeleton_up()),
                Not(restored(r)),
                Not(zone_on(r)),
            ],
            eff=lambda n, r: [
                (zone_on(r), True),
                (shed(r), False),
                (on_rota(r), False),
                (cleared(r), False),
            ],
        )
        self.action(
            "reconnect_demand",
            {"n": network, "r": region},
            pre=lambda n, r: [
                runs(n, r),
                grid_up(),
                cleared(r),
                Not(generation_short()),
                Not(margin_thin()),
            ],
            eff=lambda n, r: [
                (shed(r), False),
                (on_rota(r), False),
                (cleared(r), False),
            ],
        )
        self.action(
            "share_priority_register",
            {"n": network, "f": forum, "r": region},
            pre=lambda n, f, r: [
                runs(n, r),
                covers(f, r),
                scg_active(f),
                dark(r),
                Not(register_shared(r)),
            ],
            eff=lambda n, f, r: [(register_shared(r), True)],
        )

        # --- the operators of essential services ---------------------------

        self.action(
            "fill_fuel_tanks",
            {"o": operator},
            pre=lambda o: [grid_up(), generation_short(), Not(fuelled(o))],
            eff=lambda o: [(fuelled(o), True)],
        )
        self.action(
            "start_backup",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                cut_off(o, r),
                Not(service_up(o)),
                Not(backup_on(o)),
                fuelled(o),
            ],
            eff=lambda o, r: [(backup_on(o), True), (service_up(o), True)],
        )
        self.action(
            "resume_on_mains",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                # not cut_off
                Not(shed(r)),
                Or(grid_up(), restored(r), zone_on(r)),
                Or(Not(on_rota(r)), protected(o)),
                Or(Not(service_up(o)), backup_on(o)),
            ],
            eff=lambda o, r: [(service_up(o), True), (backup_on(o), False)],
        )
        self.action(
            "bring_in_water",
            {"o": operator, "r": region},
            pre=lambda o, r: [
                serves(o, r),
                water(o),
                Not(service_up(o)),
                Not(emergency_water(r)),
            ],
            eff=lambda o, r: [(emergency_water(r), True)],
        )
        self.action(
            "clean_up_sewage",
            {"o": operator, "r": region},
            pre=lambda o, r: [serves(o, r), water(o), service_up(o), polluted(r)],
            eff=lambda o, r: [(polluted(r), False)],
        )

        # --- the government ------------------------------------------------

        self.action(
            "convene_cobr",
            {"g": government},
            pre=lambda g: [
                Or(Not(grid_up()), generation_short()),
                Not(cobr_active()),
            ],
            eff=lambda g: [(cobr_active(), True)],
        )
        self.action(
            "allocate_fuel",
            {"g": government, "o": operator},
            pre=lambda g, o: [cobr_active(), Not(fuelled(o))],
            eff=lambda g, o: [(fuelled(o), True)],
        )
        # a rota lasts as long as the shortfall, but spares protected sites
        self.action(
            "order_rota_disconnection",
            {"g": government, "n": network, "r": region},
            pre=lambda g, n, r: [
                runs(n, r),
                cobr_active(),
                grid_up(),
                generation_short(),
                Not(shed(r)),
                Not(on_rota(r)),
            ],
            eff=lambda g, n, r: [
                (on_rota(r), True),
                (generation_short(), False),
                (margin_thin(), True),
            ],
        )
        self.action(
            "approve_military_aid",
            {"g": government, "f": forum},
            pre=lambda g, f: [cobr_active(), aid_requested(f), Not(military_aid(f))],
            eff=lambda g, f: [(military_aid(f), True)],
        )
        # `o` is whose masts carry the alert; once they are dead, radio is left
        self.action(
            "send_emergency_alert",
            {"g": government, "o": operator},
            pre=lambda g, o: [
                mobile(o),
                service_up(o),
                Not(grid_up()),
                Not(public_informed()),
            ],
            eff=lambda g, o: [(public_informed(), True)],
        )
        self.action(
            "broadcast_by_radio",
            {"g": government, "o": operator},
            pre=lambda g, o: [
                mobile(o),
                Not(service_up(o)),
                cobr_active(),
                Not(grid_up()),
                Not(public_informed()),
            ],
            eff=lambda g, o: [(public_informed(), True)],
        )

        # --- the local resilience forums -----------------------------------

        self.action(
            "form_scg",
            {"f": forum, "r": region},
            pre=lambda f, r: [covers(f, r), dark(r), Not(scg_active(f))],
            eff=lambda f, r: [(scg_active(f), True)],
        )
        self.action(
            "request_military_aid",
            {"f": forum, "g": government},
            pre=lambda f, g: [scg_active(f), Not(aid_requested(f))],
            eff=lambda f, g: [(aid_requested(f), True)],
        )
        # by the register's addresses, or by troops knocking on every door
        self.action(
            "check_on_vulnerable",
            {"f": forum, "r": region},
            pre=lambda f, r: [
                covers(f, r),
                scg_active(f),
                dark(r),
                Or(register_shared(r), military_aid(f)),
                Not(cared_for(r)),
            ],
            eff=lambda f, r: [(cared_for(r), True)],
        )
        self.action(
            "police_disorder",
            {"f": forum, "r": region},
            pre=lambda f, r: [covers(f, r), scg_active(f), disorder(r)],
            eff=lambda f, r: [(disorder(r), False)],
        )

        # --- the regulator -------------------------------------------------

        self.action(
            "open_investigation",
            {"a": regulator, "s": system_operator},
            pre=lambda a, s: [
                grid_up(),
                Or(has_collapsed(), demand_was_cut()),
                Not(generation_short()),
                Not(investigated(s)),
            ],
            eff=lambda a, s: [(investigated(s), True)],
        )
