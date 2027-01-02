RANKS = "23456789TJQKA"


def _rank(hand):
    cards = hand.split()
    if len(cards) != 5:
        raise ValueError("a poker hand must contain five cards")
    values = []
    suits = []
    seen = set()
    for card in cards:
        if len(card) != 2 or card[0] not in RANKS or card[1] not in "SHDC" or card in seen:
            raise ValueError(f"invalid card: {card}")
        seen.add(card)
        values.append(RANKS.index(card[0]) + 2)
        suits.append(card[1])
    counts = {value: values.count(value) for value in set(values)}
    groups = {}
    for value, count in counts.items():
        groups.setdefault(count, []).append(value)
    for group in groups.values():
        group.sort(reverse=True)
    flush = len(set(suits)) == 1
    unique = sorted(set(values), reverse=True)
    straight_high = None
    if len(unique) == 5 and unique[0] - unique[-1] == 4:
        straight_high = unique[0]
    elif unique == [14, 5, 4, 3, 2]:
        straight_high = 5
    if straight_high is not None and flush:
        return (8, straight_high)
    if 4 in groups:
        return (7, groups[4][0], groups[1][0])
    if 3 in groups and 2 in groups:
        return (6, groups[3][0], groups[2][0])
    if flush:
        return (5, *unique)
    if straight_high is not None:
        return (4, straight_high)
    if 3 in groups:
        return (3, groups[3][0], *sorted(groups[1], reverse=True))
    if 2 in groups and len(groups[2]) == 2:
        pairs = sorted(groups[2], reverse=True)
        return (2, pairs[0], pairs[1], groups[1][0])
    if 2 in groups:
        return (1, groups[2][0], *sorted(groups[1], reverse=True))
    return (0, *unique)


def best_hands(hands):
    if not hands:
        return []
    ranks = [_rank(hand) for hand in hands]
    best = max(ranks)
    return [hand for hand, rank in zip(hands, ranks) if rank == best]
