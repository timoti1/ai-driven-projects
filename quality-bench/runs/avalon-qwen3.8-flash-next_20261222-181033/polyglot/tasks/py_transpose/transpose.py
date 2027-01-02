def transpose(text):
    if text == "":
        return []
    rows = text.split("\n")
    width = max((len(row) for row in rows), default=0)
    result = []
    for col in range(width):
        cells = []
        for row in rows:
            if col < len(row):
                cells.append((row[col], True))
            else:
                cells.append((" ", False))
        # trailing cells that are only padding are dropped (never pad to the right)
        while cells and not cells[-1][1]:
            cells.pop()
        result.append("".join(char for char, _ in cells))
    return result
