"""
Instances from news coverage: the contract, not yet the code.

A news source answers the same question as `FileSource` (give me an
`Instance` of this topic) from a live situation instead of a file. The
domain stays fixed; only these fields are read from the coverage:

    objects       the entities in the coverage, typed by the topic's types
                  (an operator, an agency, an area, a state ...). GDELT's
                  actor codes and Google News entity mentions are mapped to
                  the topic's types by a per-topic table.
    init          the facts the coverage reports as holding now ("water
                  company X issued a boil notice" -> no `(safe town)`);
                  GDELT event codes (CAMEO) map to fluents per topic.
    actors        the entities that act in the coverage.
    preferences   the actors' stakes: defaults per role from the topic,
                  adjusted by what the coverage says they want.
    concerns, conventional, budget
                  the analyst's framing; defaults per topic.
    source        the query, the time window and the article URLs, so every
                  fact can be traced to what reported it.

Every fact must cite the article it came from, and `RiskTopic.problem`
refuses an instance whose names do not fit the domain, so a mapping error
fails loudly rather than producing a quiet, wrong world.
"""

from typing import List

from nrr_topics.sources import InstanceSource
from nrr_topics.topic import Instance


class _NotBuilt(InstanceSource):
    """A news source that is planned but not built."""

    feed = ""

    def names(self, topic: str) -> List[str]:
        raise NotImplementedError(f"instances from {self.feed} are not built yet")

    def instance(self, topic: str, name: str) -> Instance:
        raise NotImplementedError(f"instances from {self.feed} are not built yet")


class GdeltSource(_NotBuilt):
    """Instances from the GDELT event and GKG feeds (planned)."""

    feed = "GDELT"


class GoogleNewsSource(_NotBuilt):
    """Instances from Google News coverage (planned)."""

    feed = "Google News"
