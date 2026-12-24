"""
Paper Walls, act one: plan weeks 40 and 41 (see `paper_walls.py`).
"""

import os

from nrr_topics.topic import PddlTopic

HERE = os.path.dirname(os.path.abspath(__file__))


class PaperWallsActOne(PddlTopic):
    key = "paper_walls_act1"
    title = "Paper Walls: act one"
    path = os.path.join(HERE, "paper_walls_act1.pddl")
    happenings = (
        "ledger-called",
        "press-runs-dry",
        "review-convened",
        "courier-arrives",
        "inquiry-at-post",
        "regime-paranoid",
        "family-arrives",
    )
    # their second parameter is an agent the action is not aimed at
    principals = {
        name: (0, None)
        for name in (
            "file-report",
            "burn-report",
            "recover-report",
            "doctor-ledger",
            "warn",
            "take-blame",
            "receive-courier",
            "print-leaflets",
            "distribute",
            "expose-informer",
            "recant",
            "let-pass-courier",
            "detain-courier",
            "let-pass-family",
            "confess-gap",
            "name-route",
            "go-to-hospital",
        )
    }
