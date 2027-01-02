class BitStatusUtil:
    @staticmethod
    def add(states, stat): return states | stat
    @staticmethod
    def has(states, stat): return (states & stat) != 0
    @staticmethod
    def remove(states, stat): return states & ~stat
    @staticmethod
    def check(args):
        # args list of ints? return all? guess: check if any? Use: return True if all non-zero? 
        return all(a!=0 for a in args) if args else False
