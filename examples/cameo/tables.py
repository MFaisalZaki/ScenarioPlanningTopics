"""The CAMEO topic's lookup tables — what the news record can and cannot see.

These are topic knowledge, not engine knowledge: they say how an action
of this world reads in the GDELT feed, where it sits on the escalation
ladder, and how severe it is within its own CAMEO root. The engine reads
all three as plain data (`observable/3`, `escalationLevel/2`,
`severity/2`) and prices them itself.
"""

# how each action reads in the news feed: (CAMEO top-level root,
# how the feed scores it). Kinds: 'dyadic' scores on the acting
# pair, 'front' on the mobilizing country alone (any front),
# 'pop-country' / 'country-pop' on the country of a domestic
# (group, country) / (country, group) event, 'solo' on the lone
# actor. Dumped as observable/3 facts.
# attack/strike/join-war/liberate all read as root-19 war events;
# every sanction variant — the occupier's squeeze included — is
# root 17; covert-op is the lone root-18 class (unconventional
# violence: sabotage, deniable strikes), which is how the envelope
# tells it apart from its overt sibling skirmish.
OBSERVABLE = {
    'demand':            ('10', 'dyadic'),
    'press-demands':     ('10', 'dyadic'),
    'divert':            ('10', 'dyadic'),
    'appeal-for-support': ('02', 'dyadic'),
    'condemn':           ('11', 'dyadic'),
    'condemn-aggression': ('11', 'dyadic'),
    'open-investigation': ('09', 'dyadic'),
    'threaten':          ('13f', 'dyadic'),  # threats of FORCE
                                             # only (138x/139) —
                                             # diplomatic warnings
                                             # stay root 13 and no
                                             # longer license
                                             # story threats
    'impose-sanctions':  ('17', 'dyadic'),
    'counter-sanctions': ('17', 'dyadic'),
    'sanction-dependent': ('17', 'dyadic'),
    'sanction-supplier': ('17', 'dyadic'),
    'targeted-sanctions': ('17', 'dyadic'),
    'mobilize':          ('15', 'front'),
    'back-ally':         ('15', 'dyadic'),
    'attack':            ('19', 'dyadic'),
    'strike':            ('19', 'dyadic'),
    'join-war':          ('19', 'dyadic'),
    'offensive':         ('19', 'dyadic'),
    'occupy':            ('19', 'dyadic'),
    'liberate':          ('19', 'dyadic'),
    'exploit-occupation': ('17', 'dyadic'),
    'skirmish':          ('19', 'dyadic'),
    'covert-op':         ('18', 'dyadic'),
    'atrocity':          ('20', 'dyadic'),
    'expel-diplomats':   ('16', 'dyadic'),
    'cut-aid':           ('16', 'dyadic'),
    'cut-ties':          ('16', 'dyadic'),
    'reject-mediation':  ('12', 'dyadic'),
    'arm-ally':          ('07', 'dyadic'),
    'arm-partner':       ('07', 'dyadic'),
    'summit':            ('03', 'dyadic'),
    'consult':           ('04', 'dyadic'),
    'mediate':           ('04', 'dyadic'),
    'mediate-conflict':  ('04', 'dyadic'),
    'ceasefire':         ('08', 'dyadic'),
    'surrender':         ('08', 'dyadic'),
    'deescalate':        ('08', 'dyadic'),
    'deescalate-relief': ('08', 'dyadic'),
    'concede-demand':    ('08', 'dyadic'),
    'concede-under-duress': ('08', 'dyadic'),
    'negotiate':         ('05', 'dyadic'),
    'provide-aid':       ('07', 'dyadic'),
    'sustain-ally':      ('07', 'dyadic'),
    'answer-appeal':     ('07', 'dyadic'),
    'forge-ties':        ('06', 'dyadic'),
    'form-alliance':     ('05', 'dyadic'),
    'defect-to':         ('16', 'dyadic'),
    'renounce-alliance': ('16', 'dyadic'),
    'protest':           ('14', 'pop-country'),
    'rise-up':           ('14', 'pop-country'),
    'yield-to-pressure': ('08', 'dyadic'),
    'crackdown':         ('17', 'country-pop'),
    'crush-uprising':    ('17', 'country-pop'),
    'backslide':         ('17', 'country-pop'),
    'concede':           ('08', 'country-pop'),
    'ease-repression':   ('08', 'country-pop'),
    'promise-reforms':   ('01', 'country-pop'),
    'government-falls':  ('14', 'country-pop'),
    'demobilize':        ('08', 'front'),
    'recover':           ('06', 'solo'),
    'lift-sanctions':    ('08', 'dyadic'),
    'reward-reform':     ('08', 'dyadic'),
    'withdraw':          ('08', 'dyadic'),
    'withdraw-relief':   ('08', 'dyadic'),
}

# the escalation-ladder level per event class (unlisted = 0) and
# the within-root severity offsets the root data cannot see (a
# coup and a street protest are both root 14) — dumped as
# escalationLevel/2 and severity/2 facts; the encoding's ladder
# machinery (bolts, dangling escalation, campaigns) and frequency
# family read them as data, like observable/3
LADDER_LEVEL = {
    'attack': 4, 'strike': 4, 'offensive': 4, 'occupy': 4,
    'join-war': 4, 'liberate': 4, 'crush-uprising': 4, 'atrocity': 4,
    'skirmish': 3, 'covert-op': 3,
    'impose-sanctions': 2, 'counter-sanctions': 2,
    'sanction-dependent': 2,
    'sanction-supplier': 2, 'targeted-sanctions': 2, 'threaten': 2,
    'demand': 2,
    'press-demands': 2, 'mobilize': 2, 'arm-ally': 2, 'arm-partner': 2,
    'cut-aid': 2, 'cut-ties': 2,
    'expel-diplomats': 2, 'crackdown': 2, 'exploit-occupation': 2,
    'reject-mediation': 1, 'renounce-alliance': 1, 'backslide': 1,
    'defect-to': 1, 'divert': 1,
}

SEVERITY = {
    'government-falls': 6, 'rise-up': 2, 'atrocity': 6,
    'join-war': 4, 'surrender': 5, 'occupy': 3, 'strike': 3,
    'attack': 2, 'liberate': 2, 'offensive': 1,
    'defect-to': 4, 'renounce-alliance': 2, 'cut-ties': 1,
    'crush-uprising': 3, 'backslide': 1, 'exploit-occupation': 1,
    'concede-demand': 4, 'concede-under-duress': 4,
    'yield-to-pressure': 2,
    'form-alliance': 2, 'ceasefire': 1, 'lift-sanctions': 1,
    'reward-reform': 1, 'provide-aid': 1, 'sustain-ally': 1,
}
