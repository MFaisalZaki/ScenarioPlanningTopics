"""
Paper Walls, act one: plan weeks 40 and 41 (see `paper_walls.py`). Nine people
bound by one smuggling route, each deciding whose name goes on paper.

The world moves on its own through its happenings:

    ledger-called       the office reconciles its ledger: report 4471, a month on
                        Vera's desk, must be filed, burned or passed on
    medicine-runs-down  Marta's lungs lose a step; it stops only when the
                        courier's medicine reaches her, or in hospital
    courier-arrives     the courier comes to the gate, while his route is open
    inquiry-at-post     a captain reads the gate's log: a line is missing or
                        rewritten, or a listed man is expected
    family-arrives      a family tries the gate, before it closes for good or
                        in the gap the paused route leaves
    regime-paranoid     leaflets, a gap in the ledger or a named informer
                        frighten the state: Vera, Jan or Marta, noted
                        once, is now a suspect
    review-convened     the admissions committee calls Ilona's case

The people act on it:

    vera     the archivist: reads, files, burns, recovers or forges the report;
             warns the widow, leaks the file, takes the blame, reports Jan
    jan      the dissident: prints, distributes, names the informer; hides the
             press or cuts Ilona loose; under arrest he is silent, recants or
             gives a name
    tomas    the conscript: lets a crosser pass, holds them or turns them back,
             then answers for the log
    ondra    keeps that log: rewrites the line, or reports Tomas
    ilona    the applicant: joins the circle; approached by the Section, she
             signs, renounces the circle in public, or tells her mother
    marta    the widow: stops the route, takes the clinic's weaker medicine,
             trades Ilona's name to Kastan, or goes to hospital
    berta    at the next desk: covers the gap or reports it
    kastan   the caretaker, a paid informer: he reports to the
             Section once paid, and may tell Vera about Ilona unpaid
    rybar    the Section: pays and presses informers, opens dossiers and post,
             lists the route, detains and raids, and holds the admissions review
             as his lever on the family

The Section never strikes where it has not looked: a dossier needs a person
noted twice, a query a gap or a traced file, a raid a suspect and a reason.

What the game's world (`act1.lp` and its PDDL) had and this one leaves out:

    the happening press-runs-dry with needs-paper, and the numbers unrest and
    stability, which no precondition read
    the unknowns an opening could assume. That Kastan is loyal and Berta has
    reported for years became meet-informer and press-colleague; a raid needs
    printed leaflets or a paranoid state, and a held review a cause, where a
    vindictive Rybar needed none; a route watched from the start is lost
    a border report no longer licenses regime-paranoid, nor a sheltered courier
    report-neighbour; Jan gives a name only under arrest
    the laws over whole tellings, which the criteria have no word for: among
    them gap_is_noticed, licensed_silence and no_one_unchanged
    the pair "one file per household": Vera may both file Marta and report Jan

The instances open the act at four points:

    dev            day one, before the courier's night
    leaflets       the courier came through; the leaflets are printed
    seized_parcel  the courier was held, 4471 is burned, Marta is failing
    review_week    the committee is called, and Ilona's case is held back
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
        "medicine-runs-down",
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
            "read-file",
            "file-report",
            "burn-report",
            "recover-report",
            "doctor-ledger",
            "take-blame",
            "receive-courier",
            "print-leaflets",
            "distribute",
            "recant",
            "let-pass-courier",
            "detain-courier",
            "let-pass-family",
            "confess-gap",
            "name-route",
            "go-to-hospital",
            "list-route",
        )
    }
