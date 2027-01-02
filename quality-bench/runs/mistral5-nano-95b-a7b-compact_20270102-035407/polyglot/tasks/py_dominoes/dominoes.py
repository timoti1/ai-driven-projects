def can_chain(dominoes):
    if not dominoes:
        return True

    adjacency = {}
    degree = {}
    for left, right in dominoes:
        adjacency.setdefault(left, set()).add(right)
        adjacency.setdefault(right, set()).add(left)
        degree[left] = degree.get(left, 0) + 1
        degree[right] = degree.get(right, 0) + 1

    if any(count % 2 for count in degree.values()):
        return False

    start = dominoes[0][0]
    seen = {start}
    stack = [start]
    while stack:
        vertex = stack.pop()
        for neighbor in adjacency[vertex]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return len(seen) == len(degree)
