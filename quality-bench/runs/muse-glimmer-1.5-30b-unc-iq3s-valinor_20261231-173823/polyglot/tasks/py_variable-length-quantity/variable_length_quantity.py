def encode(numbers):
    out=[]
    for n in numbers:
        if n<0: raise ValueError("negative")
        bytes_=[]
        while True:
            b=n & 0x7f; n>>=7; bytes_.append(b)
            if n==0: break
        out.extend(reversed([x|0x80 if i<len(bytes_)-1 else x for i,x in enumerate(bytes_)]))
    return bytes(out)
def decode(bytes_):
    out=[]; val=0
    for b in bytes_:
        val=(val<<7)|(b&0x7f)
        if not (b&0x80): out.append(val); val=0
    if val!=0 or (bytes_ and bytes_[-1]&0x80): raise ValueError("incomplete")
    return out
