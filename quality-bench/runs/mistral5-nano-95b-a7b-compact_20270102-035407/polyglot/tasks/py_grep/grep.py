def grep(pattern, flags, files):
    if isinstance(flags, str):
        flags = [flags]
    flag_chars = set()
    for flag in flags:
        flag_chars.update(str(flag).lstrip("-"))

    multiple = len(files) > 1
    output = []
    for filename in files:
        with open(filename, "r", encoding="utf-8") as source:
            lines = source.read().splitlines()
        matching = []
        for number, line in enumerate(lines, 1):
            subject = line.casefold() if "i" in flag_chars else line
            sought = pattern.casefold() if "i" in flag_chars else pattern
            matched = subject == sought if "x" in flag_chars else sought in subject
            if "v" in flag_chars:
                matched = not matched
            if matched:
                matching.append((number, line))
        if "l" in flag_chars:
            if matching:
                output.append(filename)
            continue
        for number, line in matching:
            prefix = f"{filename}:" if multiple else ""
            if "n" in flag_chars:
                prefix += f"{number}:"
            output.append(prefix + line)
    return output
