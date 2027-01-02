class BitStatusUtil:
    @staticmethod
    def add(states, stat):
        if isinstance(states, int):
            return states | stat
        return set(states) | {stat}

    @staticmethod
    def has(states, stat):
        if isinstance(states, int):
            return states & stat == stat
        return stat in states

    @staticmethod
    def remove(states, stat):
        if isinstance(states, int):
            return states & ~stat
        return set(states) - {stat}

    @staticmethod
    def check(args):
        if isinstance(args, dict):
            states = args.get("states", args.get("state"))
            stats = args.get("stats", args.get("stat", []))
            if isinstance(stats, (list, tuple, set)):
                return all(BitStatusUtil.has(states, stat) for stat in stats)
            return BitStatusUtil.has(states, stats)
        if isinstance(args, (tuple, list)) and len(args) == 2:
            states, stats = args
            if isinstance(stats, (list, tuple, set)):
                return all(BitStatusUtil.has(states, stat) for stat in stats)
            return BitStatusUtil.has(states, stats)
        return all(args)
