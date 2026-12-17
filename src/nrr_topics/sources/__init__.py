"""
Where instances come from. A source turns some evidence into an `Instance`
of a topic: the objects involved, the facts that hold, and the actors'
stakes. The topic's domain never changes with the source.

    FileSource       hand-written JSON files: the development instances
    news.GdeltSource, news.GoogleNewsSource
                     coverage of a live situation (not built yet; see
                     `news.py` for the contract they will meet)
"""

import os
from abc import ABC, abstractmethod
from typing import List

from nrr_topics.topic import Instance

#: the instances shipped with the repository, one folder per topic
INSTANCES = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "instances")
)


class InstanceSource(ABC):
    """Gives the instances of a topic."""

    @abstractmethod
    def names(self, topic: str) -> List[str]:
        """The instances this source has for `topic`."""

    @abstractmethod
    def instance(self, topic: str, name: str) -> Instance:
        """The instance `name` of `topic`."""


class FileSource(InstanceSource):
    """Instances as JSON files, `<root>/<topic>/<name>.json`."""

    def __init__(self, root: str = INSTANCES):
        self.root = root

    def names(self, topic: str) -> List[str]:
        folder = os.path.join(self.root, topic)
        if not os.path.isdir(folder):
            return []
        return sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json"))

    def instance(self, topic: str, name: str) -> Instance:
        return Instance.from_json(os.path.join(self.root, topic, f"{name}.json"))


__all__ = ["INSTANCES", "FileSource", "InstanceSource"]
