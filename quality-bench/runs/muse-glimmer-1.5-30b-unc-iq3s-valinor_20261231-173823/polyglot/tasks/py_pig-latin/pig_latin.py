def translate(text):
    res=[]
    for w in text.split():
        if w[0] in 'aeiou' or w[:2] in ('xr','yt'):
            res.append(w+'ay'); continue
        idx=0
        while idx<len(w):
            if w[idx]=='q' and idx+1<len(w) and w[idx+1]=='u': idx+=2
            elif w[idx] in 'aeiou': break
            else: idx+=1
        res.append(w[idx:]+w[:idx]+'ay')
    return ' '.join(res)
