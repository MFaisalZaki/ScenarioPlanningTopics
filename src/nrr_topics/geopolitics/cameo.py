"""
Conflict between countries, after the CAMEO event ontology (Conflict and
Mediation Event Observations), the coding scheme of news-derived event data
such as GDELT. It is the topic polyscene's engine was built against, brought
over from the port of it in polyscene's `tests/fixtures/cameo` (65 actions) and
then enriched.

The world is a set of countries, each with its people, and up to three
international bodies. Every pair of countries stands on one rung of a ladder
(neutral, tense, hostile, in conflict) and may trade, talk, be allied, sanction,
aid, mass forces, occupy, blockade, or have a demand or an appeal open. A
country has an economy, which is also its war chest. Its people may be
discontented, protest, be repressed, rise up, see reform, or be in need, flee
and take up arms against an occupier.

The actions stand for the kinds of event the news reports. The 100 of them fall
under 19 of the 20 top-level codes of CAMEO: 01, public statements, has none, as
words alone change nothing here. `cameo.pddl` gives each one's code, in the
wording of the CAMEO manual, version 1.1b3:

    disputes      demand, a demand pressed, a quarrel picked to divert the
                  street, condemnation, threat, expelled diplomats
    sanctions     heavy or targeted, on a dependant or a supplier, in answer to
                  others; eased, or lifted to reward reform
    energy        a supplier cuts off a country that depends on it; the gas is
                  turned on again, or bought from someone else
    grey zone     sabotage, cyber attack, a militia armed abroad and its attacks,
                  all deniable until the victim names the author; citizens
                  detained, and swapped
    nuclear       enrichment stepped up, inspectors admitted, an accord signed,
                  the site bombed
    force         a front opened or stood down, siding with an ally at war or
                  joining it, invasion, long-range strike, offensive, border
                  clash, atrocity; occupation, its tribute, its end by withdrawal
                  or liberation; blockade, its easing, and an escort through it
    settlement    summit, talks, mediation and its rejection, ceasefire, steps
                  down the ladder, concession, surrender; the truce broken, or
                  made a peace treaty
    ties          aid, arms, appeals and their answers, trade, alliances made,
                  changed and renounced, rebuilding at home and abroad
    judgement     a neutral condemns or investigates the aggressor; a draft goes
                  to the Security Council, is vetoed or adopted; peacekeepers
                  come and are expelled; a court wants a country's leaders, who
                  are handed over or not
    people        resistance to an occupier, flight, refugees taken in or turned
                  back, a corridor opened and relief delivered
    at home       protest, crackdown, concession, promises, martial law, uprising
                  and its two ends, repression eased, reforms rolled back

The first parameter is who acts: a country, its people or a body. A body acts
for its own mandate, which its preferences state. There are no happenings: a
government that falls is the country's own action. A mediator is aimed at
neither side: `principals` says so for the two mediations, as `geopolitics.lp`
(below) did.

What was mended in the port's 65 actions, which keep their names:

    detente       a step down used to bind nobody. Now it leaves a detente, under
                  which neither side demands, threatens, sanctions or attacks,
                  and the end of a war leaves a truce, which only `break-truce`
                  reopens. Enrichment stepped up ends every detente of the
                  country that does it, so an accord it breaks can be answered
                  with sanctions
    atrocity      cost its perpetrator nothing, and any side at war could do it.
                  It is now an invader's in a neighbouring country, or an
                  occupier's facing an insurgency, costs it a point, ends any
                  detente and stays on the record, for the Council and the court
    recovery      `recover` could be repeated, and in wartime. It is now once in a
                  telling, at peace; more takes a donor
    pressure      nobody concedes unless pressed; a ceasefire needs a side that is
                  hurting, or the Council; nobody invades or strikes a much
                  stronger country; an occupied or exhausted country no longer
                  gives tribute without end. An empty chest is an economy of 0
                  or less: 0 is a threshold, not a floor
    the settled   no pair steps down from hostility in talks while either side
                  holds the other's citizens, cuts its gas or arms a militia on
                  its soil, and none reaches neutral with land or ports held.
                  After a war only a peace treaty gets there. Nobody lifts
                  sanctions over enrichment or while the court wants a
                  country's leaders
    no-ops        talks are opened, and a protest begun, only where there is none

The topic also had rules for the ASP engine alone, `geopolitics.lp` (in the same
fixtures), which the criteria have no words for:

    motives       the stakes of each country, some read from the news, some
                  editorial. Kept: they are the instance's preferences
    reasons       over sixty rules by which an action with no gain to its actor
                  still has a reason: a common enemy, a mediator's trade, an
                  open appeal. Not kept: the criteria find reasons only in
                  stakes, replies and causal chains, so scenarios that rest on
                  one of these are not told
    licences      what a surprising action needs. Those of war, covert action
                  and a fallen government are preconditions of the domain. Not
                  kept: that a new trade tie needs open talks, and an alliance
                  talks or trade
    premises      four things the record cannot see, such as a quiet
                  understanding. Not kept: nothing made one true, so they did
                  nothing
    laws          19 patterns no telling may show. Those that read the state are
                  preconditions now: rebuilding in wartime, aid to a much richer
                  country, a ceasefire neither side needs, leaving an ally at
                  war, a major power that uses force without sanctioning first.
                  The detente stands in for those on re-escalating after a
                  settlement and bullying who has just conceded. Not kept: those
                  that read the order of a telling, such as climbing down from a
                  loud threat at no cost, or a war stopped the moment it began

So a reply is still reason enough for an action that gains its actor nothing, and
a telling may hold one that a historian would leave out.

The instances:

    dev               six countries in the week of 25 to 31 December 2020, no
                      war standing. About 4,100 ground actions, so its brute
                      force stops at budget 2
    three_capitals    the same week cut to Iran, Israel and the United States:
                      sanctions, a nuclear programme, and an accord or a war
    winter_gas        invented countries (the topic's own Aterra, Borel and
                      Cyra), short of war: Borel is Aterra's ally on paper
                      and depends on its gas
    restive_street    Borel is under sanctions, its people in the street
    allied_war        Aterra has invaded Borel, and Cyra has a treaty to honour
    occupied_border   Aterra holds part of Borel, and Cyra, the ally of both,
                      has them talking
    uneasy_truce      the war has stopped, but Borel's port is still blockaded
                      and a massacre is on record

The week is part record, part assumption. The old grounder (this repository at
ad18514^, topics/cameo/grounder.py) read from GDELT's events the rungs, the
talks, the discontent and the trade ties but China's with Russia and the United
States, and from its article themes most stakes in trade ties. Pairs with few
events were read over four weeks. Those two ties, the alliances, borders,
sanctions, major powers, strike reach, revisionists, economies and the other
stakes are the topic's editorial assumptions, from hand-written tables. Added
with the enrichment: the Security Council and its permanent members, and that
Iran's nuclear programme was disputed and under IAEA inspection, from the public
record; the stakes in it are editorial. Iran opens as not `enriching`, which is
no claim that it kept to the 2015 deal: the IAEA had verified 2,442.9 kg of
enriched uranium against a limit of 202.8, and enrichment up to 4.5% against
3.67% (GOV/2020/51, 11 November 2020). The fluent stands for a step well beyond
that level, and its opening value is editorial. What else the new actions could
read of these countries (militias, detained citizens, cyber attacks, energy) is
left unstated, not denied. The tellings are what the criteria admit from there, not
claims about these countries or forecasts for them.

In that week the people have no stakes on record and are told doing
nothing; the invented instances tell what people do.
"""

import os

from unified_planning.model import Problem

from nrr_topics.topic import PddlTopic

HERE = os.path.dirname(os.path.abspath(__file__))

# what the actions' thresholds and costs are; cameo.pddl says what each is for
DOCTRINE = {
    "sanctions-reach": 2,
    "mobilization-floor": 2,
    "war-chest": 3,
    "strike-chest": 4,
    "campaign-chest": 2,
    "deterrence-margin": 1,
    "spare-point": 1,
    "capacity-ceiling": 9,
    "stalemate": 4,
    "aid-reach": 3,
    "exhaustion": 0,
    "heavy-toll": 2,
    "light-toll": 1,
    "tribute": 1,
    "recovery-rate": 1,
}


class Cameo(PddlTopic):
    key = "cameo"
    title = "Conflict between countries"
    path = os.path.join(HERE, "cameo.pddl")
    # a broker is aimed at neither side, whichever of the two is named first
    principals = {"mediate": (0, None), "mediate-conflict": (0, None)}

    def domain(self) -> Problem:
        """The PDDL domain, its constants set."""
        problem = super().domain()
        promote = problem.environment.expression_manager.auto_promote
        for name, value in DOCTRINE.items():
            (constant,) = promote(value)
            problem.fluents_defaults[problem.fluent(name)] = constant
        return problem
