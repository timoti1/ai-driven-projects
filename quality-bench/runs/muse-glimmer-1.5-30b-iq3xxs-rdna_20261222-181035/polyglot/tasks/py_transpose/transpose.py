
def transpose(text):
    lines=text.split('\n')
    maxlen=max((len(l) for l in lines), default=0)
    out=[]
    for i in range(maxlen):
        row=''.join(l[i] if i<len(l) else ' ' for l in lines).rstrip()
        out.append(row)
    return '\n'.join(out)
