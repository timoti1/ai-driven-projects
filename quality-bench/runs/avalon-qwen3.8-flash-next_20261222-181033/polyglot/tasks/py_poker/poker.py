from collections import Counter

RANKS = {
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "10": 10,
    "T": 10,
    "J": 11,
    "Q": 12,
    "K": 13,
    "A": 14,
}


def parse(hand):
    cards = []
    for card in hand.split():
        rank, suit = card[:-1], card[-1]
        cards.append((RANKS[rank], suit))
    return cards


def score(hand):
    cards = parse(hand)
    ranks = sorted((rank for rank, _ in cards), reverse=True)
    suits = [suit for _, suit in cards]
    flush = len(set(suits)) == 1
    unique = sorted(set(ranks), reverse=True)

    straight = False
    straight_high = None
    if len(unique) == 5:
        if unique[0] - unique[-1] == 4:
            straight = True
            straight_high = unique[0]
        elif unique == [14, 5, 4, 3, 2]:
            straight = True
            straight_high = 5

    counts = sorted(
        [(count, rank) for rank, count in Counter(ranks).items()], reverse=True
    )

    if straight and flush:
        return (8, straight_high)
    if counts[0][0] == 4:
        return (7, counts[0][1], counts[1][1])
    if counts[0][0] == 3 and counts[1][0] == 2:
        return (6, counts[0][1], counts[1][1])
    if flush:
        return (5,) + tuple(ranks)
    if straight:
        return (4, straight_high)
    if counts[0][0] == 3:
        return (3, counts[0][1]) + tuple(rank for _, rank in counts[1:])
    if counts[0][0] == 2 and counts[1][0] == 2:
        return (2, counts[0][1], counts[1][1], counts[2][1])
    if counts[0][0] == 2:
        return (1, counts[0][1]) + tuple(rank for _, rank in counts[1:])
    return (0,) + tuple(ranks)


def best_hands(hands):
    scored = [(score(hand), hand) for hand in hands]
    best = max(score_value for score_value, _ in scored)
    return [hand for score_value, hand in scored if score_value == best]
