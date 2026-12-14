import Quartz

EMERGENCY_FLAGS = Quartz.kCGEventFlagMaskControl | Quartz.kCGEventFlagMaskAlternate


def emergency_keys_held():
    """True while Control + Option are held, in any app."""
    flags = Quartz.CGEventSourceFlagsState(Quartz.kCGEventSourceStateCombinedSessionState)
    return flags & EMERGENCY_FLAGS == EMERGENCY_FLAGS
