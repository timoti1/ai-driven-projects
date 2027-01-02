def transpose(text):
    lines = text.split("\n")
    width = max((len(line) for line in lines), default=0)
    out = []
    for c in range(width):
        chars = []
        padded = []
        for line in lines:
            if c < len(line):
                chars.append(line[c])
                padded.append(False)
            else:
                chars.append(" ")
                padded.append(True)
        # strip trailing padding spaces (but keep real trailing spaces)
        end = len(chars)
        while end > 0 and padded[end - 1] and chars[end - 1] == " ":
            end -= 1
        out.append("".join(chars[:end]))
    return "\n".join(out)