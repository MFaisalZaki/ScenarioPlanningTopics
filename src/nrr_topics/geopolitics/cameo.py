"""
Conflict between countries, after the CAMEO event ontology (Conflict and
Mediation Event Observations), the coding scheme of news-derived event data
such as GDELT. It is the topic polyscene's engine was built against, brought
over from the port of it in polyscene's `tests/fixtures/cameo`.

The world is a set of countries, each with its people. Every pair stands on one
rung of a ladder (neutral, tense, hostile, in conflict) and may trade, talk, be
allied, sanction, aid, mass forces, occupy, or have a demand or an appeal open.
A country has an economy, which is also its war chest. Its people may be
discontented, protest, be repressed, rise up, or see reform.

The actions stand for the kinds of event the news reports. The 65 of them cover
the 20 top-level codes of CAMEO:

    disputes      demand, ultimatum, a quarrel picked to divert the street,
                  condemnation, threat, expelled diplomats
    sanctions     heavy or targeted, on a dependant or a supplier, in answer to
                  others; eased, or lifted to reward reform
    force         a front opened or stood down, siding with an ally at war or
                  joining it, invasion, long-range strike, offensive, border
                  clash, covert operation, atrocity; occupation, its tribute,
                  its end by withdrawal or liberation
    settlement    summit, talks, mediation and its rejection, ceasefire, steps
                  down the ladder, concession, surrender
    ties          aid, arms, appeals and their answers, trade, alliances made,
                  changed and renounced, rebuilding
    judgement     a neutral condemns or investigates the aggressor
    at home       protest, crackdown, concession, promises, uprising and its
                  two ends, repression eased, reforms rolled back

The first parameter is who acts, a country or its people. There are no
happenings: a government that falls is the country's own action. A mediator is
aimed at neither side: `principals` says so for the two mediations, as
`geopolitics.lp` (below) did. This is an addition, the port's criteria.json has
no `principals`.

The domain is the port's, action for action; only its comments are shorter. Its
13 constants (what a war needs, what sanctions cost) have their values here, in
`DOCTRINE`, where the port repeated them in its problem file.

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
                  and a fallen government are preconditions of the domain
                  already. Not kept: that an atrocity under occupation needs an
                  open war or massed forces too, and that a new trade tie needs
                  open talks, and an alliance talks or trade
    premises      four things the record cannot see, such as a quiet
                  understanding. Not kept: nothing made one true, so they did
                  nothing
    laws          19 patterns no telling may show. Not kept. Most are about the
                  order of a whole telling: re-escalating within two steps of a
                  settlement, breaking a truce, bullying who has just conceded,
                  climbing down from a loud threat at no cost. A few read only
                  the state and could become preconditions: rebuilding in
                  wartime, aid to a much richer country, a ceasefire neither
                  side needs, leaving an ally at war, a major power that uses
                  force without sanctioning first

So a telling here may swing between threat and settlement where the old topic
would have refused it.

The instances:

    dev               six countries in the week of 25 to 31 December 2020, no
                      war standing. About 3,200 ground actions, so its brute
                      force stops at budget 2
    three_capitals    the same week cut to Iran, Israel and the United States
    restive_street    invented countries (the topic's own Aterra, Borel and
                      Cyra): Borel is under sanctions, its people in the street
    occupied_border   later in that conflict: Aterra holds part of Borel, and
                      Cyra, the ally of both, has them talking

The week is part record, part assumption. The old grounder (this repository at
ad18514^, topics/cameo/grounder.py) read from GDELT's events the rungs, the
talks, the discontent and the trade ties but China's with Russia and the United
States, and from its article themes most stakes in trade ties. Pairs with few
events were read over four weeks. Those two ties, the alliances, borders,
sanctions, major powers, strike reach, revisionists, economies and the other
stakes are the topic's editorial assumptions, from hand-written tables. The
tellings are what the criteria admit from there, not claims about these
countries or forecasts for them.

In that week the people have no stakes on record and are told doing
nothing, and no mediation, ceasefire or withdrawal comes within five actions; the
invented instances tell those.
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
    # added to the port's criteria: a broker is aimed at neither side, whichever
    # of the two is named first
    principals = {"mediate": (0, None), "mediate-conflict": (0, None)}

    def domain(self) -> Problem:
        """The PDDL domain, its constants set."""
        problem = super().domain()
        promote = problem.environment.expression_manager.auto_promote
        for name, value in DOCTRINE.items():
            (constant,) = promote(value)
            problem.fluents_defaults[problem.fluent(name)] = constant
        return problem
