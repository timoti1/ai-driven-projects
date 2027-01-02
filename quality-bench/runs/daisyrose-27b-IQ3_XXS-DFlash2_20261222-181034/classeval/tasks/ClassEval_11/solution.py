class BitStatusUtil:

    @staticmethod
    def add(states, stat):
        return states | stat

    @staticmethod
    def has(states, stat):
        return (states & stat) != 0

    @staticmethod
    def remove(states, stat):
        return states & ~stat

    @staticmethod
    def check(args):
        if isinstance(args, int):
            return args >= 0
        return all(isinstance(a, int) and a >= 0 for a in args)
