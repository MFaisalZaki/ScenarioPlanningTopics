"""The record, as tables: how ordinary each kind of move is.

`ACTION_RATE` is the novelty family's input — the weight the engine
charges a beat purely for being the KIND of thing it is. 1 is the
commonest thing in the record; 8 is the rarest the scale runs to.

The numbers below are shaped by the archives this topic is built to be
grounded in, and the shape is the point rather than the exact values:

  OxCGRT (the Oxford COVID-19 Government Response Tracker) records
  policy levels daily, per indicator, for ~185 jurisdictions across
  2020–2022. Counting only the days on which an indicator CHANGES
  level, the containment and health indicators together run to tens of
  thousands of transitions. Closing schools, banning gatherings,
  mandating masks, standing a testing policy up or down: these are the
  ordinary weather of an epidemic response, and they price at 1 and 2.
  The grounder recomputes exactly this count from the panel it is given
  (`OutbreakGrounder.action_rates`), so a data-grounded run replaces
  the hand numbers with the record's own.

  The International Health Regulations, by contrast, have produced
  EIGHT determinations of a public health emergency of international
  concern in the twenty years they have been in force — H1N1 (2009),
  polio (2014), Ebola in West Africa (2014), Zika (2016), Ebola in the
  DRC (2019), COVID-19 (2020) and mpox (2022, and again 2024). An
  event countable on two hands prices at 7. Certified elimination of a
  disease from a country is of the same order, and immune escape
  serious enough to void a campaign has been named a handful of times
  in the whole modern record.

Read the two halves of the table against each other, because the
contrast is the whole content of the novelty family here: **closing a
school is a Tuesday; declaring a public health emergency of
international concern is a decade.** A story that reaches for the rare
instruments spends its whole novelty budget doing it, and the budget is
what stops every telling from being a pandemic.

WHO Disease Outbreak News supplies the base rate for the pathogen's own
register. Roughly 3,200 DON items have been published since 1996 — a few
dozen a year, across every disease and every country — so a fresh
emergence out of a reservoir is rare where an importation down a busy
corridor is not. That asymmetry is why `emerge` prices at 6 and `seed`
at 2.

The same archive is why the RESPONSE classes are cheaper than they first
look. Nearly every outbreak the DON reports is eventually declared over,
so containing one is an ordinary outcome rather than a remarkable one;
GOARN has deployed well over a thousand times since 2000; and isolating a
known case is what every health system does every week. Those four price
at 1 to 4, and the first cut of this table had them at 2 to 5 — which was
not a judgement about the world but a failure to look at the record,
and it cost the generator a beat of story per run.
"""

ACTION_RATE = {
    # ---- [OxCGRT C1-C6] the standing measures: the ordinary weather ---
    'close-schools':            1,
    'reopen-schools':           1,
    'close-workplaces':         1,
    'reopen-workplaces':        1,
    'ban-gatherings':           1,
    'allow-gatherings':         1,
    'mandate-masks':            2,
    'lift-masks':               2,
    'order-stay-at-home':       3,
    'lift-stay-at-home':        3,

    # ---- [OxCGRT H2-H4] surveillance and the legal basis ---------------
    'scale-testing':            1,
    'trace-contacts':           2,
    'stand-down-surveillance':  3,
    'declare-emergency':        3,
    'end-emergency':            3,
    'surge-hospitals':          4,
    'rebuild-capacity':         4,

    # ---- [OxCGRT C8] the border ----------------------------------------
    'screen-arrivals':          1,
    'quarantine-arrivals':      2,
    'resume-travel':            2,
    'reopen-border':            3,
    'seal-border':              4,
    'ease-arrivals':            4,

    # ---- the pathogen's own register ------------------------------------
    'seed':                     2,
    'establish':                2,
    'surge':                    3,
    'wane':                     2,
    'recede':                   2,
    'overwhelm-care':           4,
    'overwhelm-care-strained':  5,
    'resurge':                  5,
    'emerge':                   6,
    'escape-immunity':          7,

    # ---- the state against the pathogen ---------------------------------
    'screen-and-isolate':       1,
    'vaccinate':                3,
    'suppress-transmission':    4,
    'contain-outbreak':         4,
    'certify-elimination':      7,

    # ---- bilateral aid and its withdrawal --------------------------------
    'donate-countermeasures':   3,
    'deploy-team':              4,
    'withhold-supplies':        5,
    'lift-embargo':             5,

    # ---- [IHR] the coordinator: rare by construction ---------------------
    'notify-who':               2,
    'request-assistance':       2,
    'deploy-mission':           3,
    'allocate-countermeasures': 4,
    'close-mission':            5,
    'issue-recommendations':    6,
    'declare-over':             6,
    'declare-pheic':            7,
}
