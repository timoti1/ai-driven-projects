from math import gcd
def encode(plain_text,a,b):
    if gcd(a,26)!=1: raise ValueError("a and m must be coprime.")
    out=[]
    for ch in plain_text.lower():
        if ch.isalpha(): out.append(chr((a*(ord(ch)-97)+b)%26+97))
        elif ch.isdigit(): out.append(ch)
    s=''.join(out)
    return ' '.join(s[i:i+5] for i in range(0,len(s),5))
def decode(ciphered_text,a,b):
    if gcd(a,26)!=1: raise ValueError("a and m must be coprime.")
    inv=pow(a,-1,26)
    out=[]
    for ch in ciphered_text:
        if ch.isalpha(): out.append(chr((inv*(ord(ch.lower())-97-b))%26+97))
        elif ch.isdigit(): out.append(ch)
    return ''.join(out)
