def transpose(text):
    if not isinstance(text, str):
        rows = list(text)
    else:
        rows = text.splitlines()
    width = max((len(row) for row in rows), default=0)
    output = []
    for column in range(width):
        last = max((index for index, row in enumerate(rows) if len(row) > column), default=None)
        if last is None:
            continue
        line = "".join(rows[index][column] if len(rows[index]) > column else " "
                       for index in range(last + 1))
        output.append(line)
    return "\n".join(output)
