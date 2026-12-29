"""
Threats from states and home defence (NRR 2026 spotlight 2; risk 10:
conventional attacks on infrastructure, significant impact, 1-5%).

The register's spotlight: persistent sub-threshold threats from states raise
the chance that the UK is pushed quickly into crisis. Hybrid threats include
large cyber attacks on power grids and sabotage of undersea cables, pipelines
and transport to disrupt essential services; disinformation and the malign
use of social media aim at public trust and community cohesion.

The model is strategic: it says that a step is taken and what it costs, never
how. An asset lies offshore (a cable, a pipeline) or onshore (a substation, a
depot), and carries one essential service. Two things are scarce across assets:
one offshore repair vessel is at hand, whichever asset needs it, and the UK has
one force to spare for protection.

    happenings   anchor_drag(a)        an ordinary ship breaks an offshore
                                       asset, as most cable faults come about
                 services_degrade(a)   a broken asset takes its service down,
                                       unless the load was moved elsewhere
                 leak(s)               the press learns that talks with the
                                       state are being held in private
    actors       a hostile state surveys assets, hires criminal proxies and
                 plants footholds in control systems; it can use them for
                 sabotage from a ship, sabotage by the proxies or a cyber
                 disruption, exploit a lost service with disinformation,
                 retaliate against sanctions and expulsions, or pull back,
                 which holds until it is named in public
                 the government protects a site or a stretch of seabed (it has
                 forces for one), detains the suspect ship, and then chooses:
                 attribute in public, and so sanction the state and expel its
                 diplomats, or warn it in private. It calls NATO Article 4
                 consultations and rebuts disinformation
                 the NCSC finds a foothold, and may trace who runs it, which
                 yields evidence while the intruder stays in place
                 Counter Terrorism Policing arrests the proxies and brings
                 National Security Act 2023 charges, which the CPS authorises
                 with the Attorney General's consent
                 an asset's operator hardens it, reroutes its load where
                 an alternative exists, hires the one repair ship, repairs, and
                 evicts an intruder from its systems
                 an ally shares intelligence, which makes a later attribution
                 a joint one and gives the police a lead on hired proxies,
                 sends a patrol, or brokers talks
"""

from unified_planning.shortcuts import And, Not, Or

from nrr_topics.topic import RiskTopic


class StateThreats(RiskTopic):
    key = "state_threats"
    nrr = "10"
    title = "Threats from states: attacks on infrastructure"
    happenings = ("anchor_drag", "services_degrade", "leak")
    # Hostile acts are deniable, so they are directed at nobody: the
    # government's answer needs evidence, not just a grievance. Actions of the
    # NCSC, the police and operators against the state's agents are not
    # addressed to the state either.
    principals = {
        name: (0, None)
        for name in (
            "survey_asset",
            "recruit_proxies",
            "pre_position",
            "sabotage",
            "sabotage_by_proxy",
            "disrupt",
            "spread_disinformation",
            "detain_ship",
            "protect",
            "consult_nato",
            "counter_messaging",
            "find_foothold",
            "trace_foothold",
            "arrest_proxies",
            "charge_proxies",
            "harden",
            "reroute",
            "charter_repair_ship",
            "repair",
            "evict",
            "send_patrol",
        )
    }

    def build(self, problem):
        state, government, asset = (
            self.type("state"),
            self.type("government"),
            self.type("asset"),
        )
        cyber_centre, police, operator, ally = (
            self.type("cyber_centre"),
            self.type("police"),
            self.type("operator"),
            self.type("ally"),
        )
        # the asset and its service
        offshore = self.fluent("offshore", a=asset)
        owns = self.fluent("owns", o=operator, a=asset)
        asset_ok = self.fluent("asset_ok", a=asset)
        service_up = self.fluent("service_up", a=asset)
        rerouted = self.fluent("rerouted", a=asset)
        # this asset has an alternative of its own (another cable, other supply)
        spare_route = self.fluent("spare_route", a=asset)
        locked_out = self.fluent("locked_out", a=asset)
        ship_free = self.fluent("ship_free")
        ship_at = self.fluent("ship_at", a=asset)
        # its protection
        hardened = self.fluent("hardened", a=asset)
        guarded = self.fluent("guarded", a=asset)
        # committed once, never freed: a watch is kept up for the whole crisis
        forces_free = self.fluent("forces_free")
        network_secured = self.fluent("network_secured", a=asset)
        # what the state holds ready
        # a survey is noticed: a ship loitering offshore, or reconnaissance seen on land
        mapped = self.fluent("mapped", a=asset)
        proxies = self.fluent("proxies", s=state)
        foothold = self.fluent("foothold", s=state, a=asset)
        foothold_known = self.fluent("foothold_known", s=state, a=asset)
        # what is known about who did it
        ship_suspected = self.fluent("ship_suspected", s=state)
        proxies_suspected = self.fluent("proxies_suspected", s=state)
        in_custody = self.fluent("in_custody", s=state)
        charged = self.fluent("charged", s=state)
        evidence = self.fluent("evidence", s=state)
        intel_shared = self.fluent("intel_shared", s=state)
        # the dispute between the states
        attributed = self.fluent("attributed", s=state)
        backed = self.fluent("backed", s=state)
        sanctioned = self.fluent("sanctioned", s=state)
        expelled = self.fluent("expelled", s=state)
        channel_open = self.fluent("channel_open", s=state)
        talks = self.fluent("talks", s=state)
        # it has pulled back, and keeps to that until it is named in public
        stood_down = self.fluent("stood_down", s=state)
        tension_high = self.fluent("tension_high")
        nato_consulted = self.fluent("nato_consulted")
        # the public
        disinformation = self.fluent("disinformation")
        trust_high = self.fluent("trust_high")

        # --- happenings -------------------------------------------------------
        self.action(
            "anchor_drag",
            {"a": asset},
            # no suspect and no evidence: nothing here can be attributed
            pre=lambda a: [offshore(a), asset_ok(a), Not(hardened(a))],
            eff=lambda a: [(asset_ok(a), False)],
        )
        self.action(
            "services_degrade",
            {"a": asset},
            pre=lambda a: [Not(asset_ok(a)), service_up(a), Not(rerouted(a))],
            eff=lambda a: [(service_up(a), False)],
        )
        self.action(
            "leak",
            {"s": state},
            pre=lambda s: [talks(s), Not(attributed(s)), trust_high()],
            eff=lambda s: [(trust_high(), False)],
        )

        # --- the hostile state ------------------------------------------------
        self.action(
            "survey_asset",
            {"s": state, "a": asset},
            # onshore, the work is done by officers under diplomatic cover
            pre=lambda s, a: [
                asset_ok(a),
                Not(mapped(a)),
                Not(guarded(a)),
                Or(offshore(a), Not(expelled(s))),
            ],
            eff=lambda s, a: [(mapped(a), True)],
        )
        self.action(
            "recruit_proxies",
            {"s": state},
            pre=lambda s: [Not(proxies(s)), Not(stood_down(s))],
            eff=lambda s: [(proxies(s), True)],
        )
        self.action(
            "pre_position",
            {"s": state, "a": asset},
            pre=lambda s, a: [
                Not(foothold(s, a)),
                Not(network_secured(a)),
                Not(stood_down(s)),
            ],
            eff=lambda s, a: [(foothold(s, a), True)],
        )
        self.action(
            "sabotage",
            {"s": state, "a": asset},
            pre=lambda s, a: [
                Not(stood_down(s)),
                offshore(a),
                mapped(a),
                asset_ok(a),
                Not(guarded(a)),
                Not(hardened(a)),
            ],
            eff=lambda s, a: [(asset_ok(a), False), (ship_suspected(s), True)],
        )
        self.action(
            "sabotage_by_proxy",
            {"s": state, "a": asset},
            pre=lambda s, a: [
                Not(stood_down(s)),
                Not(offshore(a)),
                proxies(s),
                mapped(a),
                asset_ok(a),
                Not(guarded(a)),
                Not(hardened(a)),
            ],
            eff=lambda s, a: [(asset_ok(a), False), (proxies_suspected(s), True)],
        )
        self.action(
            "disrupt",
            {"s": state, "a": asset},
            # using a foothold gives it away
            pre=lambda s, a: [
                Not(stood_down(s)),
                foothold(s, a),
                asset_ok(a),
                service_up(a),
                Not(rerouted(a)),
            ],
            eff=lambda s, a: [
                (service_up(a), False),
                (locked_out(a), True),
                (foothold_known(s, a), True),
            ],
        )
        self.action(
            "spread_disinformation",
            {"s": state, "a": asset},
            # a campaign exploits a crisis already under way, whoever caused it;
            # it falls flat once allies have jointly named the state
            pre=lambda s, a: [
                Not(stood_down(s)),
                Not(disinformation()),
                Not(service_up(a)),
            ],
            eff=lambda s, a: [
                (disinformation(), True),
                (trust_high(), False, Not(backed(s))),
            ],
        )
        self.action(
            "retaliate",
            {"s": state, "g": government},
            pre=lambda s, g: [channel_open(s), Or(sanctioned(s), expelled(s))],
            eff=lambda s, g: [(channel_open(s), False), (tension_high(), True)],
        )
        self.action(
            "pull_back",
            {"s": state, "g": government},
            # the way out that talks offer: it stops, and hopes not to be named
            pre=lambda s, g: [
                talks(s),
                Or(tension_high(), proxies(s), disinformation()),
            ],
            eff=lambda s, g: [
                (tension_high(), False),
                (proxies(s), False),
                (disinformation(), False),
                (talks(s), False),
                (stood_down(s), True),
            ],
        )

        # --- the government ---------------------------------------------------
        self.action(
            "protect",
            {"g": government, "a": asset},
            # a patrol over the seabed, or police and military guards on land
            pre=lambda g, a: [
                forces_free(),
                asset_ok(a),
                Not(guarded(a)),
                Or(mapped(a), tension_high()),
            ],
            eff=lambda g, a: [(guarded(a), True), (forces_free(), False)],
        )
        self.action(
            "detain_ship",
            {"g": government, "s": state},
            pre=lambda g, s: [ship_suspected(s)],
            eff=lambda g, s: [
                (ship_suspected(s), False),
                (evidence(s), True),
                (tension_high(), True),
            ],
        )
        self.action(
            "attribute",
            {"g": government, "s": state},
            # an ally whose intelligence is used signs too; talks end here
            pre=lambda g, s: [
                Or(evidence(s), intel_shared(s)),
                Not(attributed(s)),
            ],
            eff=lambda g, s: [
                (attributed(s), True),
                (stood_down(s), False),
                (backed(s), True, intel_shared(s)),
                (talks(s), False),
            ],
        )
        self.action(
            "warn_privately",
            {"g": government, "s": state},
            pre=lambda g, s: [
                Or(evidence(s), intel_shared(s)),
                channel_open(s),
                Not(attributed(s)),
                Not(talks(s)),
            ],
            eff=lambda g, s: [(talks(s), True)],
        )
        self.action(
            "sanction",
            {"g": government, "s": state},
            pre=lambda g, s: [attributed(s), Not(sanctioned(s))],
            eff=lambda g, s: [(sanctioned(s), True)],
        )
        self.action(
            "expel_diplomats",
            {"g": government, "s": state},
            pre=lambda g, s: [Or(attributed(s), charged(s)), Not(expelled(s))],
            eff=lambda g, s: [(expelled(s), True)],
        )
        self.action(
            "consult_nato",
            {"g": government, "s": state},
            pre=lambda g, s: [
                Not(nato_consulted()),
                Or(tension_high(), attributed(s)),
            ],
            eff=lambda g, s: [(nato_consulted(), True)],
        )
        self.action(
            "counter_messaging",
            {"g": government},
            pre=lambda g: [Or(disinformation(), Not(trust_high()))],
            eff=lambda g: [(disinformation(), False), (trust_high(), True)],
        )

        # --- the NCSC and the police ------------------------------------------
        self.action(
            "find_foothold",
            {"n": cyber_centre, "s": state, "a": asset},
            pre=lambda n, s, a: [foothold(s, a), Not(foothold_known(s, a))],
            eff=lambda n, s, a: [(foothold_known(s, a), True)],
        )
        self.action(
            "trace_foothold",
            {"n": cyber_centre, "s": state, "a": asset},
            # evidence, at the price of leaving the intruder where it is: once the
            # operator evicts it, there is nothing left to trace
            pre=lambda n, s, a: [
                foothold(s, a),
                foothold_known(s, a),
                Not(evidence(s)),
            ],
            eff=lambda n, s, a: [(evidence(s), True)],
        )
        self.action(
            "arrest_proxies",
            {"p": police, "s": state},
            pre=lambda p, s: [proxies(s), proxies_suspected(s)],
            eff=lambda p, s: [
                (proxies(s), False),
                (proxies_suspected(s), False),
                (in_custody(s), True),
                (evidence(s), True),
            ],
        )
        self.action(
            "charge_proxies",
            {"p": police, "s": state},
            # in open court, so the link to the state is public
            pre=lambda p, s: [in_custody(s), Not(charged(s))],
            eff=lambda p, s: [(charged(s), True)],
        )

        # --- the operators ----------------------------------------------------
        self.action(
            "harden",
            {"o": operator, "a": asset},
            pre=lambda o, a: [
                owns(o, a),
                asset_ok(a),
                Not(hardened(a)),
                Or(mapped(a), tension_high()),
            ],
            eff=lambda o, a: [(hardened(a), True)],
        )
        self.action(
            "reroute",
            {"o": operator, "a": asset},
            pre=lambda o, a: [
                owns(o, a),
                spare_route(a),
                Not(rerouted(a)),
                Not(And(asset_ok(a), service_up(a))),
            ],
            eff=lambda o, a: [
                (rerouted(a), True),
                (service_up(a), True),
            ],
        )
        self.action(
            "charter_repair_ship",
            {"o": operator, "a": asset},
            pre=lambda o, a: [owns(o, a), offshore(a), Not(asset_ok(a)), ship_free()],
            eff=lambda o, a: [(ship_at(a), True), (ship_free(), False)],
        )
        self.action(
            "repair",
            {"o": operator, "a": asset},
            # the ship is free again; where an intruder has locked the operator
            # out, the asset's own service (and so its alternative route) has
            # to wait until the intruder is out
            pre=lambda o, a: [
                owns(o, a),
                Not(asset_ok(a)),
                Or(Not(offshore(a)), ship_at(a)),
            ],
            eff=lambda o, a: [
                (asset_ok(a), True),
                (service_up(a), True, Not(locked_out(a))),
                (rerouted(a), False, Not(locked_out(a))),
                (ship_free(), True, ship_at(a)),
                (ship_at(a), False),
            ],
        )
        self.action(
            "evict",
            {"o": operator, "s": state, "a": asset},
            pre=lambda o, s, a: [owns(o, a), foothold(s, a), foothold_known(s, a)],
            eff=lambda o, s, a: [
                (foothold(s, a), False),
                (foothold_known(s, a), False),
                (network_secured(a), True),
                (locked_out(a), False),
                (service_up(a), True, asset_ok(a)),
                (rerouted(a), False, asset_ok(a)),
            ],
        )

        # --- the ally ---------------------------------------------------------
        self.action(
            "share_intelligence",
            {"f": ally, "g": government, "s": state},
            # tracks of the suspect ship, what consultations bring out, or word of
            # hired proxies, on which the police can act before an attack
            pre=lambda f, g, s: [
                Not(intel_shared(s)),
                Not(attributed(s)),
                Or(ship_suspected(s), nato_consulted(), proxies(s)),
            ],
            eff=lambda f, g, s: [
                (intel_shared(s), True),
                (proxies_suspected(s), True, proxies(s)),
            ],
        )
        self.action(
            "send_patrol",
            {"f": ally, "a": asset},
            pre=lambda f, a: [
                nato_consulted(),
                offshore(a),
                asset_ok(a),
                Not(guarded(a)),
            ],
            eff=lambda f, a: [(guarded(a), True)],
        )
        self.action(
            "broker_talks",
            {"f": ally, "s": state},
            # an ally that signed the attribution is no go-between
            pre=lambda f, s: [tension_high(), Not(backed(s)), Not(talks(s))],
            eff=lambda f, s: [(talks(s), True)],
        )
