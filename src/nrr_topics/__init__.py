"""
Topics for polyscene: risks of the UK National Risk Register 2026, and the
worlds of games, as scenario planning problems.

    from nrr_topics import TOPICS, load
    problem, criteria = load("power_outage")              # the dev instance
    problem, criteria = load("flooding", "instances/flooding/dev.json")

A risk builds its domain with the unified_planning API and a game world reads
its own from PDDL; an instance (a
JSON file now, news coverage later) fills in who is involved, what holds and
what each actor wants. The pair runs through any polyscene backend.
"""

from typing import Dict, Optional, Tuple, Type

from polyscene.criteria import Criteria
from unified_planning.model import Problem

from nrr_topics.games.paper_walls import PaperWalls
from nrr_topics.games.paper_walls_act1 import PaperWallsActOne
from nrr_topics.geopolitics.cameo import Cameo
from nrr_topics.risks.flooding import Flooding
from nrr_topics.risks.pandemic import Pandemic
from nrr_topics.risks.power_outage import PowerOutage
from nrr_topics.risks.state_threats import StateThreats
from nrr_topics.risks.terrorism import Terrorism
from nrr_topics.risks.water_supply import WaterSupply
from nrr_topics.sources import FileSource, InstanceSource
from nrr_topics.topic import Instance, PddlTopic, RiskTopic, Topic

RISKS = (PowerOutage, WaterSupply, Flooding, Pandemic, Terrorism, StateThreats)
GAMES = (PaperWalls, PaperWallsActOne)
GEOPOLITICS = (Cameo,)
TOPICS: Dict[str, Type[Topic]] = {t.key: t for t in (*RISKS, *GAMES, *GEOPOLITICS)}
"""Every topic, by key."""


def load(
    key: str, instance: Optional[str] = None, source: Optional[InstanceSource] = None
) -> Tuple[Problem, Criteria]:
    """The problem and criteria of topic `key` on an instance: the JSON file
    `instance`, else the instance named "dev" from `source` (the shipped
    instances by default)."""
    topic = TOPICS[key]()
    if instance is not None:
        return topic.problem(Instance.from_json(instance))
    return topic.problem((source or FileSource()).instance(key, "dev"))


__all__ = [
    "GAMES",
    "GEOPOLITICS",
    "RISKS",
    "TOPICS",
    "FileSource",
    "Instance",
    "InstanceSource",
    "PddlTopic",
    "RiskTopic",
    "Topic",
    "load",
]
