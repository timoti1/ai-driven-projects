class BitStatusUtil:

    @staticmethod
    def add(states, stat):
        """Add a bit status to the current states."""
        return states | stat

    @staticmethod
    def has(states, stat):
        """Check whether all bits of stat are set in states."""
        return (states & stat) == stat

    @staticmethod
    def remove(states, stat):
        """Remove the bits of stat from states."""
        return states & ~stat

    @staticmethod
    def check(args):
        """Check that every status bit in args[1:] is set in states (args[0])."""
        states, stats = args[0], args[1:]
        return all(BitStatusUtil.has(states, stat) for stat in stats)