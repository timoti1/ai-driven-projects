def can_chain(dominoes):
    dominoes = [list(d) for d in dominoes]
    if not dominoes:
        return []

    used = [False] * len(dominoes)
    chain = []

    def dfs(current):
        if len(chain) == len(dominoes):
            return chain[0][0] == current
        for i, d in enumerate(dominoes):
            if used[i]:
                continue
            if d[0] == current:
                used[i] = True
                chain.append([d[0], d[1]])
                if dfs(d[1]):
                    return True
                chain.pop()
                used[i] = False
            elif d[1] == current:
                used[i] = True
                chain.append([d[1], d[0]])
                if dfs(d[0]):
                    return True
                chain.pop()
                used[i] = False
        return False

    chain.append([dominoes[0][0], dominoes[0][1]])
    used[0] = True
    result = dfs(dominoes[0][1])
    if result:
        return list(chain)
    return False