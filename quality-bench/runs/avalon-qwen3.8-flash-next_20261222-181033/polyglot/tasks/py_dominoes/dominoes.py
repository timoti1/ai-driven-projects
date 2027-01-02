from collections import Counter


def can_chain(dominoes):
    if not dominoes:
        return []

    deg = Counter()
    for a, b in dominoes:
        deg[a] += 1
        deg[b] += 1
    if any(v % 2 for v in deg.values()):
        return None

    stones = list(dominoes)
    n = len(stones)
    used = [False] * n
    path = []

    def dfs(cur, start_val):
        if len(path) == n:
            return cur == start_val
        for i, (a, b) in enumerate(stones):
            if used[i]:
                continue
            if a == cur:
                used[i] = True
                path.append((a, b))
                if dfs(b, start_val):
                    return True
                path.pop()
                used[i] = False
            elif b == cur:
                used[i] = True
                path.append((b, a))
                if dfs(a, start_val):
                    return True
                path.pop()
                used[i] = False
        return False

    first = stones[0]
    for flipped in (False, True):
        a, b = (first[1], first[0]) if flipped else first
        used[:] = [False] * n
        path[:] = []
        used[0] = True
        path.append((a, b))
        if dfs(b, a):
            return list(path)
    return None
