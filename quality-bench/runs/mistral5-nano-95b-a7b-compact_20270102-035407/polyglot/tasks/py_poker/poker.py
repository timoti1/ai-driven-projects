def best_hands(hands):
    ranks = {"2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7,
             "8": 8, "9": 9, "10": 10, "J": 11, "Q": 12, "K": 13, "A": 14}

    def score(hand):
        cards = []
        for card in hand.split(","):
            card = card.strip()
            rank, suit = card.split(" of ")
            cards.append((ranks[rank], suit))
        values = [card[0] for card in cards]
        counts = {}
        for value in values:
            counts[value] = counts.get(value, 0) + 1
        groups = sorted(counts.items(), key=lambda item: (item[1], item[0]), reverse=True)
        unique = sorted(counts)
        straight_high = None
        if len(unique) == 5:
            if unique[-1] - unique[0] == 4:
                straight_high = unique[-1]
            elif unique == [2, 3, 4, 5, 14]:
                straight_high = 5
        flush = len({card[1] for card in cards}) == 1
        descending = tuple(sorted(values, reverse=True))

        if flush and straight_high is not None:
            return 8, (straight_high,)
        if groups[0][1] == 4:
            return 7, (groups[0][0], groups[1][0])
        if groups[0][1] == 3 and groups[1][1] == 2:
            return 6, (groups[0][0], groups[1][0])
        if flush:
            return 5, descending
        if straight_high is not None:
            return 4, (straight_high,)
        if groups[0][1] == 3:
            return 3, (groups[0][0],) + tuple(sorted((v for v in values if v != groups[0][0]), reverse=True))
        if groups[0][1] == 2 and groups[1][1] == 2:
            pairs = sorted((groups[0][0], groups[1][0]), reverse=True)
            kicker = next(v for v in values if v not in pairs)
            return 2, (pairs[0], pairs[1], kicker)
        if groups[0][1] == 2:
            pair = groups[0][0]
            return 1, (pair,) + tuple(sorted((v for v in values if v != pair), reverse=True))
        return 0, descending

    if not hands:
        return []
    scored = [(hand, score(hand)) for hand in hands]
    best = max(key for _, key in scored)
    return [hand for hand, key in scored if key == best]
