import os

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, 'cameo-v7')   # frozen previous model; also
                                            # home of the problem files
CAMEO_V8 = os.path.join(HERE, 'cameo-v8')   # the live domain (v7 + the
                                            # de-escalation package)
