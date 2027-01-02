
def grep(pattern, flags, files):
    # flags list like ["-n","-i"] or string? handle both
    if isinstance(flags, str): flags=[flags]
    flagset=set()
    for f in flags:
        flagset.add(f.lstrip('-'))
    # flags may be combined? assume separate
    result=[]
    for fname in files:
        with open(fname) as fh: lines=fh.read().splitlines()
        matched=False
        for idx, line in enumerate(lines,1):
            if 'i' in flagset: pat,ln=pattern.lower(),line.lower()
            else: pat,ln=pattern,line
            if 'x' in flagset: ok=(ln==pat)
            else: ok=(pat in ln)
            if 'v' in flagset: ok=not ok
            if ok:
                matched=True
                if 'l' in flagset: continue
                prefix=""
                if len(files)>1: prefix=f"{fname}:"
                if 'n' in flagset: prefix+=f"{idx}:"
                result.append(prefix+line)
        if 'l' in flagset and matched: result.append(fname)
    return result
