(define (problem v1) (:domain aladdin_sabre)
(:objects 
 Aladdin Jafar Jasmine - human
 Dragon Genie - monster
 Lamp - item
 Castle Mountain - place
)

(:init
 (path Castle Mountain)
 (path Mountain Castle)
 
 (alive Aladdin)
 (master Jafar Aladdin)
 (character-at Aladdin Castle)

 (alive Jafar)
 (character-at Jafar Castle)

 (alive Jasmine)
 (character-at Jasmine Castle)

 (alive Dragon)
 (character-at Dragon Mountain)
 (item-with Lamp Dragon)

 (alive Genie)
 (character-inside Genie Lamp)
)

(:goal (and
    ;todo: put the goal condition here
))

)
