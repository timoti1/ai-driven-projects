class BitStatusUtil:
    @staticmethod
    def add(states, stat):
        return states | stat

    @staticmethod
    def has(states, stat):
        return bool(states & stat)

    @staticmethod
    def remove(states, stat):
        return states & ~stat

    @staticmethod
    def check(args):
        return all(isinstance(arg, int) for arg in args)
