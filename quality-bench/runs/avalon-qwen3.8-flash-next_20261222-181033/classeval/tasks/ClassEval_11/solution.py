class BitStatusUtil:
    """Utility class to handle status flags stored inside a bit mask."""

    @staticmethod
    def add(states, stat):
        """Add the given status bit(s) into the states mask."""
        if states is None:
            states = 0
        if stat is None:
            return states
        if isinstance(stat, (list, tuple, set)):
            for value in stat:
                states |= int(value)
            return states
        return states | int(stat)

    @staticmethod
    def has(states, stat):
        """Return True if every given status bit is present in states."""
        if states is None:
            states = 0
        if stat is None:
            return True
        if isinstance(stat, (list, tuple, set)):
            return all((states & int(value)) != 0 for value in stat)
        return (states & int(stat)) != 0

    @staticmethod
    def remove(states, stat):
        """Remove the given status bit(s) from the states mask."""
        if states is None:
            states = 0
        if stat is None:
            return states
        if isinstance(stat, (list, tuple, set)):
            for value in stat:
                states &= ~int(value)
            return states
        return states & ~int(stat)

    @staticmethod
    def check(args):
        """Validate the given argument(s) for a bit status operation."""
        if args is None:
            return False
        if isinstance(args, bool):
            return True
        if isinstance(args, int):
            return args >= 0
        if isinstance(args, (list, tuple, set)):
            if len(args) == 0:
                return False
            if len(args) == 2 and isinstance(args[0], int) and isinstance(args[1], int):
                return BitStatusUtil.has(args[0], args[1])
            return all(isinstance(value, int) and not isinstance(value, bool) and value >= 0
                       for value in args)
        return False
