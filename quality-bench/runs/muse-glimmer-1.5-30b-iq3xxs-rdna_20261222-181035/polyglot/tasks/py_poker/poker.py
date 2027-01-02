
def best_hands(hands):
    def parse(h):
        ranks=[]; suits=[]
        for card in h.split():
            ranks.append(card[:-1]); suits.append(card[-1])
        vals={'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'10':10,'J':11,'Q':12,'K':13,'A':14}
        return sorted([vals[r] for r in ranks], reverse=True), ranks, suits
    def score(h):
        v, ranks, suits = parse(h)
        from collections import Counter
        cnt=Counter(v)
        flush=len(set(suits))==1
        straight=False
        uniq=sorted(set(v))
        if len(uniq)==5 and uniq[-1]-uniq[0]==4: straight=True
        if set(v)=={14,5,4,3,2}: straight=True
        pairs=sorted([k for k,c in cnt.items() if c==2], reverse=True)
        trips=sorted([k for k,c in cnt.items() if c==3], reverse=True)
        quads=sorted([k for k,c in cnt.items() if c==4], reverse=True)
        if quads: return (7, quads[0], tuple(v))
        if trips and pairs: return (6, trips[0], pairs[0])
        if flush and straight: return (5, max(v), tuple(v))
        if trips: return (4, trips[0], tuple(sorted(v, reverse=True)))
        if len(pairs)==2: return (3, tuple(pairs), tuple(v))
        if pairs: return (2, pairs[0], tuple(v))
        if straight: return (1, max(v), tuple(v))
        if flush: return (0, max(v), tuple(v))
        return (-1, tuple(v))
    scored=[(score(h), h) for h in hands]
    best=max(s for s,_ in scored)
    return [h for s,h in scored if s==best]
