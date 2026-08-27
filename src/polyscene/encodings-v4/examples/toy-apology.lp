#program base.

action(action(("apologise", bo, ada))).
precondition(action(("apologise",bo,ada)), variable(("dispute",ada,bo)),
             value(variable(("dispute",ada,bo)),true)).
postcondition(action(("apologise",bo,ada)), effect(unconditional), variable(("dispute",ada,bo)),
             value(variable(("dispute",ada,bo)),false)).

actionIntensity("apologise", 0).  actionSign("apologise", neg).
gateWeight("apologise", 7).
rarity("apologise", 1).
