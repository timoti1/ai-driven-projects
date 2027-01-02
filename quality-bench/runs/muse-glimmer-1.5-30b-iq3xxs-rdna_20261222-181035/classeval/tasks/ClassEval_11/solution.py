
class BitStatusUtil:
    @staticmethod
    def add(states, stat):
        # states is int bitmask; add stat bit
        return states | stat
    @staticmethod
    def has(states, stat):
        return bool(states & stat)
    @staticmethod
    def remove(states, stat):
        return states & ~stat
    @staticmethod
    def check(args):
        # guess: check if all? args maybe (states, *stats) or dict? Return True if all present?
        if not args: return False
        states=args[0]
        return all(BitStatusUtil.has(states, s) for s in args[1:])
