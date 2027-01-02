from collections import Counter


def best_hands(hands):
    def rank(tok):
        body = tok[:-1]
        if body == "T":
            return 10
        if body == "J":
            return 11
        if body == "Q":
            return 12
        if body == "K":
            return 13
        if body == "A":
            return 14
        return int(body)

    def key(hand):
        toks = hand.split()
        ranks = sorted((rank(t) for t in toks), reverse=True)
        suits = [t[-1] for t in toks]
        counts = Counter(ranks)
        cnt_items = sorted(((c, r) for r, c in counts.items()),
                           key=lambda cr: (-cr[0], -cr[1]))
        distinct = sorted(set(ranks))
        flush = len(set(suits)) == 1
        n = len(ranks)
        straight = n == 5 and len(distinct) == 5 and distinct[-1] - distinct[0] == 4
        wheel = n == 5 and sorted(distinct) == [1, 2, 3, 4, 14]
        if wheel:
            straight = True
            high = 5
        elif straight:
            high = distinct[-1]

        if straight and flush:
            cat = 8
        elif counts.most_common(1)[0][0] == 4:
            cat = 7
        elif sorted(c for c, _ in cnt_items) == [2, 3]:
            cat = 6
        elif flush:
            cat = 5
        elif straight:
            cat = 4
        elif counts.most_common(1)[0][0] == 3:
            cat = 3
        elif sum(1 for c, _ in cnt_items if c == 2) == 2:
            cat = 2
        elif sum(1 for c, _ in cnt_items if c == 2) == 1:
            cat = 1
        else:
            cat = 0

        tiebreak = tuple((c, r) for c, r in cnt_items)
        if straight:
            return (cat, high) + tiebreak
        return (cat,) + tiebreak

    best = max(key(h) for h in hands)
    return [h for h in hands if key(h) == best]