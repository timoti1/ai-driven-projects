def transpose(text):
    lines=text.split("\n")
    maxlen=max((len(l) for l in lines),default=0)
    out=[]
    for i in range(maxlen):
        chars=[]
        for line in lines:
            if i<len(line): chars.append(line[i])
            elif chars: chars.append(" ")
        out.append("".join(chars).rstrip())
    return "\n".join(out)
