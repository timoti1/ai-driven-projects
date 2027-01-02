def _matches(line, pattern, flags):
    if "-x" in flags:
        if "-i" in flags:
            return line.lower() == pattern.lower()
        return line == pattern
    if "-i" in flags:
        return pattern.lower() in line.lower()
    return pattern in line


def grep(pattern, flags, files):
    flags = list(flags)
    results = []

    if "-l" in flags:
        for filename in files:
            with open(filename) as handle:
                lines = handle.read().splitlines()
            for line in lines:
                if _matches(line, pattern, flags):
                    results.append(filename)
                    break
        return results

    show_filename = len(files) > 1
    for filename in files:
        with open(filename) as handle:
            lines = handle.read().splitlines()
        for number, line in enumerate(lines, start=1):
            matched = _matches(line, pattern, flags)
            if "-v" in flags:
                matched = not matched
            if not matched:
                continue
            prefix = ""
            if show_filename:
                prefix += filename + ":"
            if "-n" in flags:
                prefix += str(number) + ":"
            results.append(prefix + line)
    return results
