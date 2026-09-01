#const horizon = 5.

#program base.

variable(variable(("trade",    ada, bo))).
variable(variable(("dispute",  ada, bo))).
variable(variable(("dispute",  bo,  ada))).
variable(variable(("feud",     ada, bo))).
variable(variable(("feud",     bo,  ada))).
variable(variable(("penalty",  ada, bo))).
variable(variable(("penalty",  bo,  ada))).
variable(variable(("penalty",  cy,  ada))).
variable(variable(("sabotage", ada, bo))).
variable(variable(("talks",    ada, bo))).

variable(variable(("water", ada))).  numVariable(variable(("water", ada))).
variable(variable(("water", bo))).   numVariable(variable(("water", bo))).

action(action(("accuse",  ada, bo))).
action(action(("accuse",  bo,  ada))).
action(action(("fine",    ada, bo))).
action(action(("fine",    bo,  ada))).
action(action(("fine",    cy,  ada))).
action(action(("divert",  ada, bo))).
action(action(("divert",  bo,  ada))).
action(action(("settle",  ada, bo))).
action(action(("settle",  bo,  ada))).
action(action(("mediate", cy,  ada, bo))).
action(action(("tamper",  ada, bo))).
action(action(("inspect", bo,  ada))).

precondition(action(("accuse",X,Y)), variable(("dispute",X,Y)),
             value(variable(("dispute",X,Y)),false)) :- action(action(("accuse",X,Y))).
postcondition(action(("accuse",X,Y)), effect(unconditional), variable(("dispute",X,Y)),
             value(variable(("dispute",X,Y)),true))  :- action(action(("accuse",X,Y))).

precondition(action(("fine",X,Y)), variable(("penalty",X,Y)),
             value(variable(("penalty",X,Y)),false))    :- action(action(("fine",X,Y))).
precondition(action(("fine",cy,ada)), variable(("feud",ada,bo)),
             value(variable(("feud",ada,bo)),true)).
postcondition(action(("fine",X,Y)), effect(unconditional), variable(("penalty",X,Y)),
             value(variable(("penalty",X,Y)),true))     :- action(action(("fine",X,Y))).

precondition(action(("divert",X,Y)), variable(("penalty",X,Y)),
             value(variable(("penalty",X,Y)),true))     :- action(action(("divert",X,Y))).
postcondition(action(("divert",X,Y)), effect(unconditional), variable(("feud",X,Y)),
             value(variable(("feud",X,Y)),true))     :- action(action(("divert",X,Y))).
postcondition(action(("divert",X,Y)), effect(unconditional), variable(("trade",ada,bo)),
             value(variable(("trade",ada,bo)),false)) :- action(action(("divert",X,Y))).
numEffect(action(("divert",X,Y)), variable(("water",Y)), -2) :- action(action(("divert",X,Y))).

precondition(action(("settle",X,Y)), variable(("penalty",Y,X)),
             value(variable(("penalty",Y,X)),true))     :- action(action(("settle",X,Y))).
postcondition(action(("settle",X,Y)), effect(unconditional), variable(("penalty",Y,X)),
             value(variable(("penalty",Y,X)),false))    :- action(action(("settle",X,Y))).

precondition(action(("mediate",cy,ada,bo)), variable(("feud",ada,bo)),
             value(variable(("feud",ada,bo)),true)).
postcondition(action(("mediate",cy,ada,bo)), effect(unconditional), variable(("talks",ada,bo)),
             value(variable(("talks",ada,bo)),true)).

precondition(action(("tamper",ada,bo)), variable(("sabotage",ada,bo)),
             value(variable(("sabotage",ada,bo)),false)).
postcondition(action(("tamper",ada,bo)), effect(unconditional), variable(("sabotage",ada,bo)),
             value(variable(("sabotage",ada,bo)),true)).

precondition(action(("inspect",bo,ada)), variable(("sabotage",ada,bo)),
             value(variable(("sabotage",ada,bo)),true)).
postcondition(action(("inspect",bo,ada)), effect(unconditional), variable(("dispute",bo,ada)),
             value(variable(("dispute",bo,ada)),true)).

initialState(V, value(V,true)) :- V = variable(("trade",ada,bo)).
holds(V, value(V,true), 0) :- initialState(V, value(V,true)).
holds(V, value(V,5), 0)    :- V = variable(("water",ada)).
holds(V, value(V,6), 0)    :- V = variable(("water",bo)).
numval(V,X,0) :- holds(V, value(V,X), 0), numVariable(V).

agent(ada).  agent(bo).  agent(cy).

actionIntensity("accuse",  1).  actionSign("accuse",  pos).
actionIntensity("fine",    2).  actionSign("fine",    pos).
actionIntensity("divert",  3).  actionSign("divert",  pos).
actionIntensity("settle",  0).  actionSign("settle",  neg).
actionIntensity("tamper",  2).  actionSign("tamper",  pos).
actionIntensity("inspect", 1).  actionSign("inspect", pos).

ladderRank("dispute", 1).  ladderRank("feud", 2).
tieRel("trade").           tieFluent("trade").
pressureMark("penalty").   settlingClass("settle").
brokerSymClass("mediate"). capacityFluent("water").
covertClass("tamper").     gateWeight("settle", 6).

motive(ada, variable(("trade", ada, bo)), 4).

rarity("accuse", 1).  rarity("fine",    2).  rarity("settle", 1).
rarity("mediate", 2). rarity("divert",  6).  rarity("tamper", 8).
rarity("inspect", 1).
rarityOn("fine", cy, ada, 4).

inPool(novelty, surprise).      inPool(contact, surprise).
inPool(pacing, conduct).        inPool(repetition, conduct).
inPool(motivation, conduct).    inPool(selfinterest, conduct).
inPool(knowledge, conduct).     inPool(continuity, conduct).
poolCap(surprise, 12, 5).       poolCap(conduct, 6, 5).

incompatible(variable(("trade", ada, bo)), true,
             variable(("feud",  ada, bo)), true).

driftWhile(variable(("water", ada)), -1, 2, variable(("feud", ada, bo))).
driftWhile(variable(("water", bo)),  -1, 2, variable(("feud", ada, bo))).
scheduledEvent(dry_spell, 3).
eventAdds(dry_spell, variable(("water", ada)), -1).
eventAdds(dry_spell, variable(("water", bo)),  -1).

#program step(t).

caused(V,Val,t) :- occurs(A,t), postcondition(A,effect(unconditional),V,Val).
:- occurs(A,t), precondition(A,V,Val), not holds(V,Val,t-1).

holds(V,Val,t) :- caused(V,Val,t).
modified(V,t)  :- caused(V,_,t).
holds(V,Val,t) :- holds(V,Val,t-1), not modified(V,t).
numval(V,X,t)  :- holds(V, value(V,X), t), numVariable(V).

#program check(t).
#external query(t).
