def can_chain(dominoes):
    if not dominoes:
        return False
    adjacency = {}
    degree = {}
    for domino in dominoes:
        if len(domino) != 2:
            return False
        a, b = domino
        adjacency.setdefault(a, []).append(b)
        adjacency.setdefault(b, []).append(a)
        degree[a] = degree.get(a, 0) + 1
        degree[b] = degree.get(b, 0) + 1
    if any(value % 2 for value in degree.values()):
        return False
    start = next(iter(adjacency))
    reached = {start}
    stack = [start]
    while stack:
        vertex = stack.pop()
        for neighbor in adjacency[vertex]:
            if neighbor not in reached:
                reached.add(neighbor)
                stack.append(neighbor)
    return reached == set(adjacency)
