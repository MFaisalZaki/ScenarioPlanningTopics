"""
Paper Walls: the story worlds of a game about an archivist in the last weeks
of a police state (Polyscene-Games, prototypes/paper-walls-branches-concept).

    paper_walls        the first week's world: the archivist, the dissident,
                       the informer, the officer and the conscript at the gate
    paper_walls_act1   the first act, from the narrative brief: nine agents,
                       the courier's route, the daughter's admissions review

The domains are PDDL files. The preferences of the instances are those of the
game's polyscene topic files (`paper-walls.lp`, `act1.lp`).
"""

import os

from nrr_topics.topic import PddlTopic

HERE = os.path.dirname(os.path.abspath(__file__))


class PaperWalls(PddlTopic):
    key = "paper_walls"
    title = "Paper Walls: week one"
    path = os.path.join(HERE, "paper_walls.pddl")
    happenings = ("crowd-gathers", "regime-wavers", "regime-panics")
    # their second parameter is an agent the action is not aimed at
    principals = {
        name: (0, None)
        for name in ("expose-informer", "raid", "query-ledger", "report-neighbour")
    }
