def can_chain(dominoes):
    if not dominoes: return True
    from collections import Counter
    # check counts: each number occurrences? Domino chain condition: multiset counts: numbers appear even? Actually chain exists iff graph Eulerian trail in multigraph with vertices 0-9 edges dominoes.
    # Use Eulerian trail check: vertices with odd degree <=2, and connected (ignoring isolated)
    deg=Counter()
    adj=set()
    for a,b in dominoes:
        deg[a]+=1; deg[b]+=1; adj.add(a); adj.add(b)
    odd=sum(1 for v in deg.values() if v%2)
    if odd not in (0,2): return False
    # connectivity via BFS
    from collections import defaultdict
    g=defaultdict(list)
    for a,b in dominoes: g[a].append(b); g[b].append(a)
    start=dominoes[0][0]; seen=set(); stack=[start]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); stack.extend(g[u])
    return all(v in seen for v in adj)
