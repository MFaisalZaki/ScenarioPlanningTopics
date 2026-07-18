import os

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, 'cameo-v7')   # frozen reference model; also
                                            # home of the problem files
CAMEO_V8 = os.path.join(HERE, 'cameo-v8')   # frozen previous model (v7 +
                                            # the de-escalation package)
CAMEO_V9 = os.path.join(HERE, 'cameo-v9')   # frozen previous model (v8 +
                                            # the incident tier)
CAMEO_V10 = os.path.join(HERE, 'cameo-v10')  # frozen previous model (v9 +
                                             # directed mobilization)
CAMEO_V11 = os.path.join(HERE, 'cameo-v11')  # frozen previous model (v10 +
                                             # dynamic alliances)
CAMEO_V12 = os.path.join(HERE, 'cameo-v12')  # frozen previous model (v11 +
                                             # domestic depth)
CAMEO_V13 = os.path.join(HERE, 'cameo-v13')  # frozen previous model (v12 +
                                             # the loop closures)
CAMEO_V14 = os.path.join(HERE, 'cameo-v14')  # the live domain (v13 +
                                             # stakes and consequences)
