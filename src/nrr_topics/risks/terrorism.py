"""
Terrorist attack in a publicly accessible location (NRR 2026, risk 3:
significant impact, >25%).

The register's spotlight: attack methods include vehicles, knives,
explosives and fire, with deliberate intent to harm in public spaces; attacks
cause deaths, injuries and lasting psychological harm, and investigations and
damage can close transport infrastructure for long periods.

The attacker's side is kept abstract on purpose: a plot begins, moves on, and
an attack happens or does not. The choices are on the side that prevents,
protects, responds and recovers. The world takes the Terrorism (Protection of
Premises) Act 2025, "Martyn's Law", as in force, though its duties on venues
only start after an implementation period of at least two years.

    happenings   radicalisation(c)     someone is drawn towards terrorism
                 tip_off(c)            a report from the public gives a plotting
                                       or fugitive cell away
                 false_alarm(v)        a crowd believes that an attack is on
                 victims_deteriorate(v)  casualties without care die of wounds
                                       that could have been survived
                 tensions_rise(v)      rumour and blame after an attack turn
                                       communities on one another
    actors       a cell (or a lone actor) moves from belief to plot, attacks a
                 venue that is open and unprotected, attacks again while at
                 large, and spreads propaganda, which also gives it away.
                 JTAC, independent of ministers, sets the threat level:
                 severe, critical, and back down a step at a time once the
                 cell is disrupted and no other is a live threat.
                 Responders are the police and the ambulance service, told
                 apart by `police` and `ambulance`; either may declare a major
                 incident (JESIP). Police arrest a known cell, send armed
                 officers to one venue at a time (to patrol, to an alarm or to
                 an attack in progress), cordon an attack site (closing the
                 transport around it), examine the scene and hand it back. The
                 ambulance service sends crews forward on a joint assessment
                 of risk, before the scene is secure, or treats the casualties
                 once the police hold the cordon: safer, but slower.
                 The NHS clears beds under its mass casualty plan (cancelling
                 planned care), or, in a declared major incident, disperses
                 the casualties to other trauma centres; later it restores
                 planned care.
                 A venue operator adopts a protection plan with trained staff,
                 secures its venue when the threat is raised, answers danger
                 by evacuating (and closing) or, with a plan, by lockdown and
                 first aid, ends the lockdown once no attacker is at large,
                 and reopens.
                 The regulator (the Security Industry Authority) serves a
                 compliance notice on a venue without a plan.
                 Government sends in troops (Operation Temperer) to free
                 stretched armed officers when the level is critical, and
                 answers for an attack, once the attacker is caught, with a
                 quick internal review or a statutory public inquiry.
                 A council refers someone at risk to Prevent (support through
                 its Channel panel), brings communities together at a vigil and
                 opens an assistance centre for survivors and families.
"""

from unified_planning.shortcuts import And, Forall, Not, Or, Variable

from nrr_topics.topic import RiskTopic


class Terrorism(RiskTopic):
    key = "terrorism"
    nrr = "3"
    title = "Terrorist attack in a publicly accessible location"
    happenings = (
        "radicalisation",
        "tip_off",
        "false_alarm",
        "victims_deteriorate",
        "tensions_rise",
    )
    principals = {
        # the threat level is about a cell, not directed at it
        "raise_threat_to_severe": (0, None),
        "raise_threat_to_critical": (0, None),
        "lower_threat_level": (0, None),
        # an operator secures its own venue: the venue is not a target actor
        "secure_venue": (0, None),
    }

    def build(self, problem):
        self.declare()
        self.plot()
        self.threat_level()
        self.policing()
        self.casualties_care()
        self.venues()
        self.accountability()
        self.community()

    def declare(self):
        cell, venue = self.type("cell"), self.type("venue")
        responder, operator = self.type("responder"), self.type("operator")
        for name in ("assessor", "nhs", "regulator", "government", "council"):
            self.type(name)

        # the cell, from belief to plot to flight; `diverted` and `disrupted`
        # are the two ways it is stopped
        self.radicalised = self.fluent("radicalised", c=cell)
        self.diverted = self.fluent("diverted", c=cell)
        self.plotting = self.fluent("plotting", c=cell)
        self.at_large = self.fluent("at_large", c=cell)
        self.detected = self.fluent("detected", c=cell)
        self.disrupted = self.fluent("disrupted", c=cell)

        self.threat_severe = self.fluent("threat_severe")
        self.threat_critical = self.fluent("threat_critical")

        self.police = self.fluent("police", r=responder)
        self.ambulance = self.fluent("ambulance", r=responder)
        # armed officers not yet committed to a venue
        self.officers_free = self.fluent("officers_free", r=responder)
        self.troops_deployed = self.fluent("troops_deployed")
        self.major_incident = self.fluent("major_incident")
        self.transport_closed = self.fluent("transport_closed", v=venue)

        self.runs = self.fluent("runs", o=operator, v=venue)
        self.open = self.fluent("open", v=venue)
        self.plan = self.fluent("protection_plan", v=venue)
        self.notice = self.fluent("compliance_notice", v=venue)
        self.secured = self.fluent("secured", v=venue)
        self.patrolled = self.fluent("patrolled", v=venue)
        self.alarmed = self.fluent("alarmed", v=venue)
        self.crowd_in_danger = self.fluent("crowd_in_danger", v=venue)
        self.locked_down = self.fluent("locked_down", v=venue)

        self.attacked = self.fluent("attacked", v=venue)
        self.attacked_by = self.fluent("attacked_by", v=venue, c=cell)
        self.cordoned = self.fluent("cordoned", v=venue)
        self.examined = self.fluent("scene_examined", v=venue)

        # the wounded: at the scene, then waiting for a hospital bed
        self.casualties = self.fluent("casualties", v=venue)
        self.first_aid = self.fluent("first_aid", v=venue)
        self.avoidable_deaths = self.fluent("avoidable_deaths", v=venue)
        self.crews_exposed = self.fluent("crews_exposed")
        self.awaiting_surgery = self.fluent("awaiting_surgery", v=venue)
        self.planned_care = self.fluent("planned_care")

        self.tensions = self.fluent("tensions")
        self.supported = self.fluent("survivors_supported", v=venue)
        self.lessons = self.fluent("lessons_identified")
        self.answers = self.fluent("public_answers", v=venue)

    def nowhere(self, fluent):
        """No venue has `fluent`."""
        v = Variable("w", self.type("venue"))
        return Forall(Not(fluent(v)), v)

    def none_at_large(self):
        """Every attacker is caught."""
        c = Variable("loose", self.type("cell"))
        return Forall(Not(self.at_large(c)), c)

    def plot(self):
        cell, venue = self.type("cell"), self.type("venue")
        council = self.type("council")
        radicalised, plotting = self.radicalised, self.plotting
        diverted = self.diverted
        at_large, detected = self.at_large, self.detected
        self.action(
            "radicalisation",
            {"c": cell},
            pre=lambda c: [
                Not(radicalised(c)),
                Not(diverted(c)),
                Not(plotting(c)),
                Not(at_large(c)),
                Not(self.disrupted(c)),
            ],
            eff=lambda c: [(radicalised(c), True)],
        )
        self.action(
            "refer_to_prevent",
            {"a": council, "c": cell},
            pre=lambda a, c: [radicalised(c)],
            eff=lambda a, c: [(radicalised(c), False), (diverted(c), True)],
        )
        self.action(
            "advance_plot",
            {"c": cell},
            pre=lambda c: [radicalised(c)],
            eff=lambda c: [(plotting(c), True), (radicalised(c), False)],
        )
        self.action(
            "tip_off",
            {"c": cell},
            pre=lambda c: [Or(plotting(c), at_large(c)), Not(detected(c))],
            eff=lambda c: [(detected(c), True)],
        )
        # a first attack, or another by a cell still at large
        self.action(
            "attack",
            {"c": cell, "v": venue},
            pre=lambda c, v: [
                Or(plotting(c), at_large(c)),
                self.open(v),
                Not(self.attacked(v)),
                Not(self.secured(v)),
                Not(self.patrolled(v)),
                Not(self.locked_down(v)),
            ],
            eff=lambda c, v: [
                (self.attacked(v), True),
                (self.attacked_by(v, c), True),
                (self.casualties(v), True),
                (self.crowd_in_danger(v), True),
                (self.alarmed(v), False),
                (plotting(c), False),
                (at_large(c), True),
            ],
        )
        self.action(
            "spread_propaganda",
            {"c": cell},
            pre=lambda c: [at_large(c), Not(self.tensions())],
            eff=lambda c: [(self.tensions(), True), (detected(c), True)],
        )

    def threat_level(self):
        jtac, cell = self.type("assessor"), self.type("cell")
        severe, critical = self.threat_severe, self.threat_critical
        plotting, at_large = self.plotting, self.at_large
        self.action(
            "raise_threat_to_severe",
            {"j": jtac, "c": cell},
            pre=lambda j, c: [
                Or(And(self.detected(c), plotting(c)), at_large(c)),
                Not(severe()),
            ],
            eff=lambda j, c: [(severe(), True)],
        )
        self.action(
            "raise_threat_to_critical",
            {"j": jtac, "c": cell},
            pre=lambda j, c: [
                Or(And(self.detected(c), plotting(c)), at_large(c)),
                Not(critical()),
            ],
            eff=lambda j, c: [(severe(), True), (critical(), True)],
        )
        # one step at a time, and only while no other cell is a live threat; the
        # troops go home with the critical level, a venue's extra security with
        # the severe one
        other = Variable("other", cell)
        live = Or(And(self.detected(other), plotting(other)), at_large(other))
        lower = self.action(
            "lower_threat_level",
            {"j": jtac, "c": cell},
            pre=lambda j, c: [
                self.disrupted(c),
                severe(),
                Forall(Not(live), other),
            ],
            eff=lambda j, c: [
                (severe(), False, Not(critical())),
                (critical(), False),
                (self.troops_deployed(), False),
            ],
        )
        relaxed = Variable("relaxed", self.type("venue"))
        lower.add_effect(
            self.secured(relaxed), False, Not(critical()), forall=[relaxed]
        )

    def policing(self):
        responder, cell = self.type("responder"), self.type("cell")
        venue, government = self.type("venue"), self.type("government")
        police, free = self.police, self.officers_free
        attacked, cordoned = self.attacked, self.cordoned
        self.action(
            "arrest",
            {"r": responder, "c": cell},
            pre=lambda r, c: [
                police(r),
                self.detected(c),
                Or(self.plotting(c), self.at_large(c)),
            ],
            eff=lambda r, c: [
                (self.disrupted(c), True),
                (self.plotting(c), False),
                (self.at_large(c), False),
            ],
        )
        # visible patrols deter; sent to an alarm, they search and stand it
        # down; sent to an attack in progress, they end the danger
        self.action(
            "send_armed_officers",
            {"r": responder, "v": venue},
            pre=lambda r, v: [
                police(r),
                free(r),
                Or(self.threat_severe(), self.alarmed(v), self.crowd_in_danger(v)),
                Not(self.patrolled(v)),
                Or(Not(attacked(v)), self.crowd_in_danger(v)),
            ],
            eff=lambda r, v: [
                (self.patrolled(v), True),
                (free(r), False),
                (self.alarmed(v), False),
                (self.crowd_in_danger(v), False),
                (self.locked_down(v), False),
            ],
        )
        self.action(
            "deploy_troops",
            {"g": government, "r": responder},
            pre=lambda g, r: [
                police(r),
                self.threat_critical(),
                Not(self.troops_deployed()),
                Not(free(r)),
            ],
            eff=lambda g, r: [(self.troops_deployed(), True), (free(r), True)],
        )
        self.action(
            "cordon_site",
            {"r": responder, "v": venue},
            pre=lambda r, v: [
                police(r),
                attacked(v),
                # the danger is over, or armed officers have come to end it
                Or(Not(self.crowd_in_danger(v)), self.patrolled(v)),
                Not(cordoned(v)),
                Not(self.examined(v)),
            ],
            eff=lambda r, v: [
                (cordoned(v), True),
                (self.transport_closed(v), True),
                (self.open(v), False),
                (self.crowd_in_danger(v), False),
                (self.locked_down(v), False),
            ],
        )
        self.action(
            "examine_scene",
            {"r": responder, "v": venue, "c": cell},
            pre=lambda r, v, c: [
                police(r),
                cordoned(v),
                Not(self.casualties(v)),
                self.attacked_by(v, c),
                Not(self.examined(v)),
            ],
            eff=lambda r, v, c: [
                (self.examined(v), True),
                (self.detected(c), True),
            ],
        )
        self.action(
            "lift_cordon",
            {"r": responder, "v": venue},
            pre=lambda r, v: [police(r), cordoned(v), self.examined(v)],
            eff=lambda r, v: [
                (cordoned(v), False),
                (self.transport_closed(v), False),
            ],
        )

    def casualties_care(self):
        responder, venue = self.type("responder"), self.type("venue")
        nhs = self.type("nhs")
        casualties, waiting = self.casualties, self.awaiting_surgery
        self.action(
            "victims_deteriorate",
            {"v": venue},
            pre=lambda v: [
                casualties(v),
                Not(self.first_aid(v)),
                Not(self.avoidable_deaths(v)),
            ],
            eff=lambda v: [(self.avoidable_deaths(v), True)],
        )
        self.action(
            "declare_major_incident",
            {"r": responder, "v": venue},
            pre=lambda r, v: [casualties(v), Not(self.major_incident())],
            eff=lambda r, v: [(self.major_incident(), True)],
        )
        self.action(
            "send_crews_forward",
            {"r": responder, "v": venue},
            pre=lambda r, v: [
                self.ambulance(r),
                casualties(v),
                self.major_incident(),
                Not(self.cordoned(v)),
            ],
            eff=lambda r, v: [
                (casualties(v), False),
                (waiting(v), True),
                (self.crews_exposed(), True),
            ],
        )
        self.action(
            "treat_in_cordon",
            {"r": responder, "v": venue},
            pre=lambda r, v: [self.ambulance(r), casualties(v), self.cordoned(v)],
            eff=lambda r, v: [(casualties(v), False), (waiting(v), True)],
        )
        self.action(
            "clear_hospital_beds",
            {"n": nhs, "v": venue},
            pre=lambda n, v: [waiting(v)],
            eff=lambda n, v: [(waiting(v), False), (self.planned_care(), False)],
        )
        self.action(
            "disperse_casualties",
            {"n": nhs, "v": venue},
            pre=lambda n, v: [waiting(v), self.major_incident()],
            eff=lambda n, v: [(waiting(v), False)],
        )
        self.action(
            "restore_planned_care",
            {"n": nhs},
            pre=lambda n: [
                Not(self.planned_care()),
                self.nowhere(casualties),
                self.nowhere(waiting),
            ],
            eff=lambda n: [(self.planned_care(), True)],
        )

    def venues(self):
        operator, venue = self.type("operator"), self.type("venue")
        regulator = self.type("regulator")
        runs, plan, danger = self.runs, self.plan, self.crowd_in_danger
        self.action(
            "false_alarm",
            {"v": venue},
            pre=lambda v: [
                self.open(v),
                Not(self.alarmed(v)),
                Not(self.attacked(v)),
                Not(self.patrolled(v)),
            ],
            eff=lambda v: [(self.alarmed(v), True), (danger(v), True)],
        )
        self.action(
            "serve_compliance_notice",
            {"s": regulator, "v": venue},
            pre=lambda s, v: [
                Not(plan(v)),
                Not(self.notice(v)),
                Not(danger(v)),
                Not(self.casualties(v)),
            ],
            eff=lambda s, v: [(self.notice(v), True)],
        )
        # what gets a plan written: the regulator, a raised threat, or lessons
        self.action(
            "adopt_protection_plan",
            {"o": operator, "v": venue},
            pre=lambda o, v: [
                runs(o, v),
                Not(plan(v)),
                Not(danger(v)),
                Not(self.casualties(v)),
                Or(self.notice(v), self.threat_severe(), self.lessons()),
            ],
            eff=lambda o, v: [(plan(v), True), (self.notice(v), False)],
        )
        self.action(
            "secure_venue",
            {"o": operator, "v": venue},
            pre=lambda o, v: [
                runs(o, v),
                self.threat_severe(),
                Not(self.secured(v)),
                Not(self.alarmed(v)),
                Not(self.attacked(v)),
            ],
            eff=lambda o, v: [(self.secured(v), True)],
        )
        self.action(
            "evacuate",
            {"o": operator, "v": venue},
            pre=lambda o, v: [runs(o, v), self.open(v), danger(v)],
            eff=lambda o, v: [
                (danger(v), False),
                (self.open(v), False),
                (self.locked_down(v), False),
            ],
        )
        self.action(
            "lock_down",
            {"o": operator, "v": venue},
            pre=lambda o, v: [runs(o, v), self.open(v), danger(v), plan(v)],
            eff=lambda o, v: [
                (danger(v), False),
                (self.locked_down(v), True),
                (self.first_aid(v), True, self.casualties(v)),
            ],
        )
        self.action(
            "end_lockdown",
            {"o": operator, "v": venue},
            pre=lambda o, v: [
                runs(o, v),
                self.locked_down(v),
                Not(self.casualties(v)),
                self.none_at_large(),
            ],
            eff=lambda o, v: [(self.locked_down(v), False), (self.alarmed(v), False)],
        )
        self.action(
            "reopen_venue",
            {"o": operator, "v": venue},
            pre=lambda o, v: [
                runs(o, v),
                Not(self.open(v)),
                Not(self.alarmed(v)),
                Not(self.cordoned(v)),
                Not(self.threat_critical()),
                Or(Not(self.attacked(v)), self.examined(v)),
            ],
            eff=lambda o, v: [(self.open(v), True)],
        )

    def accountability(self):
        government, venue = self.type("government"), self.type("venue")
        cell = self.type("cell")
        # both wait until the attacker is caught
        self.action(
            "order_internal_review",
            {"g": government, "v": venue, "c": cell},
            pre=lambda g, v, c: [
                self.attacked_by(v, c),
                self.disrupted(c),
                Not(self.casualties(v)),
                Not(self.crowd_in_danger(v)),
                Not(self.lessons()),
            ],
            eff=lambda g, v, c: [(self.lessons(), True)],
        )
        # what a review cannot settle: deaths that care could have prevented
        self.action(
            "open_public_inquiry",
            {"g": government, "v": venue, "c": cell},
            pre=lambda g, v, c: [
                self.attacked_by(v, c),
                self.disrupted(c),
                self.examined(v),
                self.avoidable_deaths(v),
                Not(self.answers(v)),
            ],
            eff=lambda g, v, c: [(self.answers(v), True), (self.lessons(), True)],
        )

    def community(self):
        council, venue = self.type("council"), self.type("venue")
        self.action(
            "tensions_rise",
            {"v": venue},
            pre=lambda v: [
                self.attacked(v),
                Not(self.crowd_in_danger(v)),
                Not(self.tensions()),
            ],
            eff=lambda v: [(self.tensions(), True)],
        )
        self.action(
            "hold_vigil",
            {"a": council},
            pre=lambda a: [self.tensions(), self.nowhere(self.casualties)],
            eff=lambda a: [(self.tensions(), False)],
        )
        self.action(
            "open_assistance_centre",
            {"a": council, "v": venue},
            pre=lambda a, v: [
                self.attacked(v),
                self.major_incident(),
                Not(self.casualties(v)),
                Not(self.supported(v)),
            ],
            eff=lambda a, v: [(self.supported(v), True)],
        )
