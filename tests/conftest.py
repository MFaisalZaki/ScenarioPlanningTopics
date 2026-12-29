"""What every suite shares: how Hypothesis runs, and nothing more."""

import warnings

from hypothesis import HealthCheck, settings
from unified_planning.shortcuts import get_environment

# A telling is simulated step by step and an instance is solved, so an example
# takes a while, and a drawn state its action cannot happen in is passed over.
slow = [
    HealthCheck.too_slow,
    HealthCheck.filter_too_much,
    HealthCheck.data_too_large,
]
settings.register_profile("default", deadline=None, suppress_health_check=slow)
settings.load_profile("default")
get_environment().credits_stream = None
warnings.filterwarnings("ignore", category=UserWarning)
