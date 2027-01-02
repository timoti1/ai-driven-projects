def transpose(text):
    lines = text.split("\n")
    if not lines:
        return ""
    width = max((len(line) for line in lines), default=0)
    # Short rows are padded on the right; padding is trimmed from the end
    # of each transposed row, while leading spaces are significant.
    padded = [line.ljust(width) for line in lines]
    output = []
    for column in range(width):
        row = "".join(line[column] for line in padded)
        output.append(row.rstrip(" "))
    return "\n".join(output)
