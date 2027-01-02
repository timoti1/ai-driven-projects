def grep(pattern, flags, files):
    if isinstance(flags, str):
        flags = flags.split()
    if isinstance(files, str):
        files = [files]

    n_flag = "-n" in flags
    l_flag = "-l" in flags
    i_flag = "-i" in flags
    v_flag = "-v" in flags
    x_flag = "-x" in flags

    multi = len(files) > 1
    results = []
    matched_files = []

    for fname in files:
        with open(fname) as f:
            lines = f.read().splitlines()
        file_matched = False
        for num, line in enumerate(lines, 1):
            if x_flag:
                match = line == pattern
            elif i_flag:
                match = pattern.lower() in line.lower()
            else:
                match = pattern in line
            if v_flag:
                match = not match
            if match:
                file_matched = True
                if not l_flag:
                    prefix = ""
                    if multi:
                        prefix += fname + ":"
                    if n_flag:
                        prefix += str(num) + ":"
                    results.append(prefix + line)
        if l_flag and file_matched:
            matched_files.append(fname)

    if l_flag:
        return matched_files
    return results