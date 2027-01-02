def grep(pattern, flags, files):
    import os
    res=[]
    for fn in files:
        lines=open(fn).read().splitlines()
        matches=[]
        for idx,line in enumerate(lines,1):
            hay=line.lower() if 'i' in flags else line
            pat=pattern.lower() if 'i' in flags else pattern
            m = (hay==pat) if 'x' in flags else (pat in hay)
            if 'v' in flags: m=not m
            if m:
                prefix=fn+":" if len(files)>1 else ""
                if 'n' in flags: prefix+=f"{idx}:"
                matches.append(prefix+line)
        if 'l' in flags:
            if matches: res.append(fn)
        else: res.extend(matches)
    return res
