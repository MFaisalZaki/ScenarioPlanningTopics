import os

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, 'cameo-v7')   # frozen reference model; also
                                            # home of the problem files
CAMEO_V8 = os.path.join(HERE, 'cameo-v8')   # frozen previous model (v7 +
                                            # the de-escalation package)
CAMEO_V9 = os.path.join(HERE, 'cameo-v9')   # frozen previous model (v8 +
                                            # the incident tier)
CAMEO_V10 = os.path.join(HERE, 'cameo-v10')  # the live domain (v9 +
                                             # directed mobilization)
