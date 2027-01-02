def grep(pattern, flags, files):
    flags = set(flags)
    insensitive = "-i" in flags
    inverse = "-v" in flags
    exact = "-x" in flags
    numbered = "-n" in flags
    files_only = "-l" in flags
    sought = pattern.casefold() if insensitive else pattern
    output = []
    multiple = len(files) > 1
    for filename in files:
        with open(filename, encoding="utf-8") as source:
            lines = source.read().splitlines()
        matches = []
        for number, line in enumerate(lines, 1):
            candidate = line.casefold() if insensitive else line
            matched = candidate == sought if exact else sought in candidate
            if inverse:
                matched = not matched
            if matched:
                matches.append((number, line))
        if files_only:
            if matches:
                output.append(filename)
            continue
        for number, line in matches:
            prefix = ""
            if multiple:
                prefix += filename + ":"
            if numbered:
                prefix += f"{number}:"
            output.append(prefix + line)
    return output
