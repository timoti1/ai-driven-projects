def best_hands(hands):
    def score(hand):
        ranks={'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'10':10,'J':11,'Q':12,'K':13,'A':14}
        cards=[]
        for c in hand.split():
            suit=c[-1]; rank=ranks[c[:-1]]; cards.append((rank,suit))
        cards.sort()
        vals=[r for r,_ in cards]; suits=[s for _,s in cards]
        flush=len(set(suits))==1
        straight = len(set(vals))==5 and (max(vals)-min(vals)==4 or vals==[2,3,4,5,14])
        if straight and flush: return (9, max(vals) if vals!=[2,3,4,5,14] else 5, tuple(vals))
        from collections import Counter
        cnt=Counter(vals)
        groups=sorted(cnt.items(), key=lambda kv:(kv[1],kv[0]), reverse=True)
        if groups[0][1]==4: return (7, groups[0][0], tuple(vals))
        if groups[0][1]==3 and groups[1][1]==2: return (6, groups[0][0], groups[1][0], tuple(vals))
        if flush: return (5, tuple(vals))
        if straight: return (4, max(vals) if vals!=[2,3,4,5,14] else 5, tuple(vals))
        if groups[0][1]==3: return (3, groups[0][0], tuple(sorted([v for v,c in groups if c==1], reverse=True)), tuple(vals))
        if groups[0][1]==2 and groups[1][1]==2: return (2, groups[0][0], groups[1][0], tuple(vals))
        if groups[0][1]==2: return (1, groups[0][0], tuple(sorted([v for v,c in groups if c==1], reverse=True)), tuple(vals))
        return (0, tuple(vals))
    best=max(hands, key=score)
    return [h for h in hands if score(h)==score(best)]
