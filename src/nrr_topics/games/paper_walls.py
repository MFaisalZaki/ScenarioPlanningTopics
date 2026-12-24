"""
Paper Walls: the story worlds of a game about an archivist in the last weeks
of a police state (Polyscene-Games, prototypes/paper-walls-branches-concept).

    paper_walls        the whole fall, from report 4471 to the border gate
    paper_walls_act1   the first act, from the narrative brief: nine agents,
                       the courier's route, the daughter's admissions review

The state governs by paper, so what one person writes lands in another's life.
"No one is clean": every brave act costs its actor something, and every
cowardly one protects something.

The archivist reads the report on her neighbour, then files it (her household
is cleared, the neighbour is watched, the informer is paid), burns it (a gap in
the register), or warns her; she may leak the informer's file to the dissident;
when the shredding order comes she shreds the files or hides them.
The dissident prints, distributes, names the informer, recants under
observation; arrested, he signs a commitment to inform or refuses, and once
signed can buy himself free with the archivist's name.
The informer reports from conviction or for pay, or confesses once the regime
wavers.
The neighbour applies to leave, may trade a statement about the press for the
permit, and crosses.
The pastor shelters the dissident or holds a vigil, not both: after either his
bishop is told to restrain him.
The officer watches, raids, interrogates, queries the register, and in retreat
frees prisoners, grants exits, has files shredded, or orders fire.
The commander at the gate asks for orders, passes the order on, or opens.
The conscript fires, stands down, or lets one old woman through.

The happenings: a crowd gathers once there is reason enough (`unrest`), a
strike breaks out, the regime wavers and then panics, and a spokesman announces
free travel by mistake.

The domains are PDDL files. Of the prototype's topic file (`paper-walls.lp`),
the licences of the informer, the conscript and the order to fire are
preconditions here. Those of the crowd and the wavering regime are replaced by
`unrest` and by what has happened in the street; turning a prisoner has lost
its licence (panic or a vindictive officer) and is split into the officer's
interrogation and the dissident's answer. Of its laws, the two of cost (brave
acts cost, cowardly ones protect) hold only through the effects and the
instances' preferences, and `paid_silence` (a paid informer must inform) is
dropped. Its unknowns (is the informer loyal, the
garrison wavering, the officer vindictive?) are opening facts, which the
instances set differently; and its `stability` is the phases of the regime.
The instances:

    dev                week one: nothing has happened yet but the report
    arrest             week four: the dissident is in a cell, the city stirs
    gate_night         week six: a crowd at the gate, the files still whole
"""

import os

from nrr_topics.topic import PddlTopic

HERE = os.path.dirname(os.path.abspath(__file__))


class PaperWalls(PddlTopic):
    key = "paper_walls"
    title = "Paper Walls: the last weeks"
    path = os.path.join(HERE, "paper_walls.pddl")
    happenings = (
        "crowd-gathers",
        "strike-breaks-out",
        "regime-wavers",
        "regime-panics",
        "travel-announcement",
    )
    # not treated as directed at the agent in their second parameter
    principals = {
        name: (0, None)
        for name in (
            "file-report",
            "burn-report",
            "recover-report",
            "read-file",
            "expose-informer",
            "report-neighbour",
        )
    }
