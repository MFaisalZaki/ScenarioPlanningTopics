"""
Pandemic (NRR 2026, risk 56: a "disease X" pandemic, catastrophic impact,
5-25%).

The register's spotlight: a novel pathogen spreads quickly because nobody is
immune; the reasonable worst case assumes up to half the population falls
ill, and health and social care face greatly increased demand for years.

Health is devolved, so what happens is told per nation, and a nation is served
by its own government, public health agency and health service, and holds its
own PPE stockpile. The virus and the vaccine are shared by the whole UK.

A limit: closed borders reopen only as part of easing restrictions.

    happenings   importation(n)             the first cases reach a nation
                 community_transmission(n)  cases take off where people mix and
                                            neither tracing nor vaccination
                                            holds the virus down
                 hospital_surge(n)          high transmission overwhelms
                                            hospitals
                 care_home_outbreak(n)      the virus gets into care homes, from
                                            the community or with patients
                                            discharged from hospital
                 variant_emerges(n)         a variant, imported or home-grown,
                                            escapes immunity and the vaccine
                 misinformation_spreads(n)  confidence in the vaccine falls
    actors       the public health agency (UKHSA, Public Health Scotland)
                 sequences the strain, runs test and trace while cases are few
                 enough, and wins back vaccine confidence through communities
                 the government puts measures on the border, imposes
                 restrictions (at the cost of the economy and incomes), closes
                 and reopens schools, shields the vulnerable, protects care
                 homes in an outbreak (from the same PPE the NHS needs), buys
                 PPE and vaccine, and opens a statutory inquiry. It eases
                 restrictions once tracing or vaccination holds the virus down,
                 or reopens early for the economy's sake, and risks another
                 wave
                 HM Treasury pays furlough, so that people can afford to keep
                 to the restrictions
                 the NHS relieves its hospitals by opening surge capacity
                 (uses up the PPE), cancelling elective care (a backlog) or
                 discharging patients to care homes (exposes them); it restarts
                 elective care and vaccinates
                 the vaccine developer designs a vaccine, or updates it to a
                 variant, and runs its trial, for which the virus must
                 be circulating; the MHRA authorises it
                 the public of a nation, which acts under the nation's name,
                 breaks restrictions when it cannot afford them or is weary,
                 and campaigns for an inquiry
"""

from unified_planning.shortcuts import And, Not, Or, UserType

from nrr_topics.topic import RiskTopic


class Pandemic(RiskTopic):
    key = "pandemic"
    nrr = "56"
    title = "Pandemic (disease X)"
    happenings = (
        "importation",
        "community_transmission",
        "hospital_surge",
        "care_home_outbreak",
        "variant_emerges",
        "misinformation_spreads",
    )
    # the second parameter is the nation where it is done, not a party addressed
    principals = dict.fromkeys(
        (
            "identify_strain",
            "test_and_trace",
            "engage_communities",
            "border_measures",
            "impose_restrictions",
            "close_schools",
            "reopen_schools",
            "shield_vulnerable",
            "protect_care_homes",
            "replenish_ppe",
            "ease_restrictions",
            "reopen_early",
            "open_inquiry",
            "pay_furlough",
            "open_surge_capacity",
            "cancel_electives",
            "discharge_to_care_homes",
            "restart_electives",
            "vaccinate",
            "run_trial",
        ),
        (0, None),
    )

    def build(self, problem):
        nation = self.type("nation")
        body = self.type("body")
        for name in ("agency", "government", "health_service"):
            self.types[name] = UserType(name, body)
        agency = self.type("agency")
        government = self.type("government")
        health_service = self.type("health_service")
        treasury = self.type("treasury")
        developer = self.type("developer")
        regulator = self.type("regulator")

        serves = self.fluent("serves", b=body, n=nation)
        buys_vaccine = self.fluent("buys_vaccine", g=government)
        # the virus
        importation_risk = self.fluent("importation_risk", n=nation)
        spreading = self.fluent("spreading", n=nation)
        transmission_high = self.fluent("transmission_high", n=nation)
        # a strain nobody has sequenced yet circulates here
        unsequenced = self.fluent("unsequenced", n=nation)
        # the whole UK knows the strain it is up against
        strain_identified = self.fluent("strain_identified")
        # tracing or vaccination keeps R below 1 even while people mix
        held_down = self.fluent("held_down", n=nation)
        # measures and what they cost
        travel_open = self.fluent("travel_open", n=nation)
        restrictions = self.fluent("restrictions", n=nation)
        mixing = self.fluent("mixing", n=nation)
        # people have been through restrictions before
        weary = self.fluent("weary", n=nation)
        # people can afford, and are willing, to keep to restrictions
        adherence = self.fluent("adherence", n=nation)
        schools_open = self.fluent("schools_open", n=nation)
        economy_open = self.fluent("economy_open", n=nation)
        incomes_secure = self.fluent("incomes_secure", n=nation)
        furlough = self.fluent("furlough", n=nation)
        shielded = self.fluent("shielded", n=nation)
        # health and care
        overwhelmed = self.fluent("hospitals_overwhelmed", n=nation)
        electives = self.fluent("electives_running", n=nation)
        ppe_stocked = self.fluent("ppe_stocked", n=nation)
        homes_exposed = self.fluent("care_homes_exposed", n=nation)
        homes_outbreak = self.fluent("outbreak_in_care_homes", n=nation)
        excess_deaths = self.fluent("excess_deaths", n=nation)
        # the vaccine
        matched = self.fluent("vaccine_matched")
        trial_passed = self.fluent("trial_passed")
        authorised = self.fluent("vaccine_authorised")
        ordered = self.fluent("vaccine_ordered")
        confidence = self.fluent("vaccine_confidence", n=nation)
        vaccinated = self.fluent("vaccinated", n=nation)
        # accountability
        inquiry_demanded = self.fluent("inquiry_demanded", n=nation)
        inquiry_open = self.fluent("inquiry_open", n=nation)

        # --- happenings
        self.action(
            "importation",
            {"n": nation},
            pre=lambda n: [importation_risk(n), Not(spreading(n))],
            eff=lambda n: [
                (spreading(n), True),
                (unsequenced(n), True, Not(strain_identified())),
            ],
        )
        self.action(
            "community_transmission",
            {"n": nation},
            pre=lambda n: [
                spreading(n),
                mixing(n),
                Not(held_down(n)),
                Not(transmission_high(n)),
            ],
            eff=lambda n: [(transmission_high(n), True)],
        )
        self.action(
            "hospital_surge",
            {"n": nation},
            pre=lambda n: [transmission_high(n), Not(overwhelmed(n))],
            eff=lambda n: [(overwhelmed(n), True), (excess_deaths(n), True)],
        )
        self.action(
            "care_home_outbreak",
            {"n": nation},
            # an abstraction: shielding made outbreaks rarer, it did not end them
            pre=lambda n: [
                spreading(n),
                Or(transmission_high(n), homes_exposed(n)),
                Not(shielded(n)),
                Not(vaccinated(n)),
                Not(homes_outbreak(n)),
            ],
            eff=lambda n: [(homes_outbreak(n), True), (excess_deaths(n), True)],
        )
        self.action(
            "variant_emerges",
            {"n": nation},
            # carried in by travellers, or bred by heavy circulation at home
            pre=lambda n: [
                spreading(n),
                strain_identified(),
                Or(importation_risk(n), transmission_high(n)),
            ],
            eff=lambda n: [
                (unsequenced(n), True),
                (strain_identified(), False),
                (matched(), False),
                # nothing is authorised yet to vary: the update needs its own trial
                (trial_passed(), False, Not(authorised())),
                (vaccinated(n), False),
                (held_down(n), False),
            ],
        )
        self.action(
            "misinformation_spreads",
            {"n": nation},
            pre=lambda n: [matched(), confidence(n)],
            eff=lambda n: [(confidence(n), False)],
        )

        # --- the public health agency
        self.action(
            "identify_strain",
            {"a": agency, "n": nation},
            pre=lambda a, n: [serves(a, n), unsequenced(n)],
            eff=lambda a, n: [(unsequenced(n), False), (strain_identified(), True)],
        )
        self.action(
            "test_and_trace",
            {"a": agency, "n": nation},
            # high transmission swamps contact tracing
            pre=lambda a, n: [
                serves(a, n),
                strain_identified(),
                spreading(n),
                Not(transmission_high(n)),
                Not(held_down(n)),
            ],
            eff=lambda a, n: [(held_down(n), True)],
        )
        self.action(
            "engage_communities",
            {"a": agency, "n": nation},
            pre=lambda a, n: [serves(a, n), Not(confidence(n))],
            eff=lambda a, n: [(confidence(n), True)],
        )

        # --- the government
        self.action(
            "border_measures",
            {"g": government, "n": nation},
            pre=lambda g, n: [serves(g, n), importation_risk(n), travel_open(n)],
            eff=lambda g, n: [(importation_risk(n), False), (travel_open(n), False)],
        )
        self.action(
            "impose_restrictions",
            {"g": government, "n": nation},
            pre=lambda g, n: [
                serves(g, n),
                strain_identified(),
                transmission_high(n),
                # or tightens those that people have stopped keeping to
                Or(Not(restrictions(n)), mixing(n)),
            ],
            eff=lambda g, n: [
                (restrictions(n), True),
                (mixing(n), False),
                (transmission_high(n), False),
                (economy_open(n), False),
                (incomes_secure(n), False, Not(furlough(n))),
                (adherence(n), False, Or(weary(n), Not(furlough(n)))),
            ],
        )
        self.action(
            "close_schools",
            {"g": government, "n": nation},
            # people still mix elsewhere, so transmission can take off again
            pre=lambda g, n: [serves(g, n), transmission_high(n), schools_open(n)],
            eff=lambda g, n: [(schools_open(n), False), (transmission_high(n), False)],
        )
        self.action(
            "reopen_schools",
            {"g": government, "n": nation},
            pre=lambda g, n: [
                serves(g, n),
                Not(schools_open(n)),
                Not(transmission_high(n)),
            ],
            eff=lambda g, n: [(schools_open(n), True)],
        )
        self.action(
            "shield_vulnerable",
            {"g": government, "n": nation},
            pre=lambda g, n: [
                serves(g, n),
                strain_identified(),
                transmission_high(n),
                Not(shielded(n)),
            ],
            eff=lambda g, n: [(shielded(n), True)],
        )
        self.action(
            "protect_care_homes",
            {"g": government, "n": nation},
            # PPE and testing for the homes, and no more untested admissions
            pre=lambda g, n: [serves(g, n), homes_outbreak(n), ppe_stocked(n)],
            eff=lambda g, n: [
                (homes_outbreak(n), False),
                (homes_exposed(n), False),
                (ppe_stocked(n), False),
            ],
        )
        self.action(
            "ease_restrictions",
            {"g": government, "n": nation},
            pre=lambda g, n: [
                serves(g, n),
                restrictions(n),
                held_down(n),
                Not(transmission_high(n)),
                Not(overwhelmed(n)),
            ],
            # shielding and border measures end only behind a vaccine, and open
            # borders let the next strain in
            eff=lambda g, n: [
                (restrictions(n), False),
                (mixing(n), True),
                (weary(n), True),
                (economy_open(n), True),
                (incomes_secure(n), True),
                (furlough(n), False),
                (shielded(n), False, vaccinated(n)),
                (importation_risk(n), True, And(vaccinated(n), Not(travel_open(n)))),
                (travel_open(n), True, vaccinated(n)),
            ],
        )
        self.action(
            "reopen_early",
            {"g": government, "n": nation},
            # for the economy, with nothing in place to stop another wave
            pre=lambda g, n: [serves(g, n), restrictions(n), Not(held_down(n))],
            eff=lambda g, n: [
                (restrictions(n), False),
                (mixing(n), True),
                (weary(n), True),
                (furlough(n), False),
                (economy_open(n), True),
                (incomes_secure(n), True),
            ],
        )
        self.action(
            "replenish_ppe",
            {"g": government, "n": nation},
            pre=lambda g, n: [serves(g, n), Not(ppe_stocked(n))],
            eff=lambda g, n: [(ppe_stocked(n), True)],
        )
        self.action(
            "order_vaccine",
            {"g": government},
            # bought at risk: the trial need not have reported
            pre=lambda g: [buys_vaccine(g), matched(), Not(ordered())],
            eff=lambda g: [(ordered(), True)],
        )
        self.action(
            "open_inquiry",
            {"g": government, "n": nation},
            # not while the emergency lasts
            pre=lambda g, n: [
                serves(g, n),
                inquiry_demanded(n),
                Not(restrictions(n)),
                Not(transmission_high(n)),
                Not(overwhelmed(n)),
                Not(inquiry_open(n)),
            ],
            eff=lambda g, n: [(inquiry_open(n), True), (inquiry_demanded(n), False)],
        )
        self.action(
            "pay_furlough",
            {"t": treasury, "n": nation},
            pre=lambda t, n: [
                Not(economy_open(n)),
                Not(incomes_secure(n)),
                Not(furlough(n)),
            ],
            eff=lambda t, n: [
                (furlough(n), True),
                (incomes_secure(n), True),
                (adherence(n), True, Not(weary(n))),
            ],
        )

        # --- the NHS
        self.action(
            "open_surge_capacity",
            {"h": health_service, "n": nation},
            pre=lambda h, n: [serves(h, n), overwhelmed(n), ppe_stocked(n)],
            eff=lambda h, n: [(overwhelmed(n), False), (ppe_stocked(n), False)],
        )
        self.action(
            "cancel_electives",
            {"h": health_service, "n": nation},
            pre=lambda h, n: [serves(h, n), overwhelmed(n), electives(n)],
            eff=lambda h, n: [(overwhelmed(n), False), (electives(n), False)],
        )
        self.action(
            "discharge_to_care_homes",
            {"h": health_service, "n": nation},
            pre=lambda h, n: [serves(h, n), overwhelmed(n)],
            eff=lambda h, n: [(overwhelmed(n), False), (homes_exposed(n), True)],
        )
        self.action(
            "restart_electives",
            {"h": health_service, "n": nation},
            pre=lambda h, n: [
                serves(h, n),
                Not(electives(n)),
                Not(overwhelmed(n)),
                Not(transmission_high(n)),
            ],
            eff=lambda h, n: [(electives(n), True)],
        )
        self.action(
            "vaccinate",
            {"h": health_service, "n": nation},
            pre=lambda h, n: [
                serves(h, n),
                spreading(n),
                authorised(),
                matched(),
                ordered(),
                confidence(n),
                Not(vaccinated(n)),
            ],
            eff=lambda h, n: [
                (vaccinated(n), True),
                (held_down(n), True),
                (transmission_high(n), False),
            ],
        )

        # --- the vaccine developer and the regulator
        self.action(
            "develop_vaccine",
            {"d": developer},
            # an update to a variant varies the authorisation it already has,
            # without a new efficacy trial
            pre=lambda d: [strain_identified(), Not(matched())],
            eff=lambda d: [(matched(), True)],
        )
        self.action(
            "run_trial",
            {"d": developer, "n": nation},
            # a modelling choice: the advance purchase pays for the efficacy trial
            pre=lambda d, n: [
                ordered(),
                matched(),
                spreading(n),
                Not(trial_passed()),
            ],
            eff=lambda d, n: [(trial_passed(), True)],
        )
        self.action(
            "authorise_vaccine",
            {"r": regulator},
            pre=lambda r: [trial_passed(), Not(authorised())],
            eff=lambda r: [(authorised(), True)],
        )

        # --- the public of a nation
        self.action(
            "break_restrictions",
            {"n": nation},
            pre=lambda n: [restrictions(n), Not(mixing(n)), Not(adherence(n))],
            eff=lambda n: [(mixing(n), True)],
        )
        self.action(
            "demand_inquiry",
            {"n": nation},
            pre=lambda n: [
                excess_deaths(n),
                Not(inquiry_demanded(n)),
                Not(inquiry_open(n)),
            ],
            eff=lambda n: [(inquiry_demanded(n), True)],
        )
