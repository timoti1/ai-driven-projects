class DecryptionUtils:
    def __init__(self, key): self.key=key
    def caesar_decipher(self, ciphertext, shift):
        res=''
        for ch in ciphertext:
            if ch.islower(): res+=chr((ord(ch)-97-shift)%26+97)
            elif ch.isupper(): res+=chr((ord(ch)-65-shift)%26+65)
            else: res+=ch
        return res
    def vigenere_decipher(self, ciphertext):
        res=''; key=self.key.lower()
        for i,ch in enumerate(ciphertext):
            if ch.isalpha():
                shift=ord(key[i%len(key)])-97
                base=97 if ch.islower() else 65
                res+=chr((ord(ch)-base-shift)%26+base)
            else: res+=ch
        return res
    def rail_fence_decipher(self, encrypted_text, rails):
        if rails<=1: return encrypted_text
        pattern=[]; idx=0; direction=1
        for _ in range(len(encrypted_text)):
            pattern.append(idx)
            if idx==0: direction=1
            elif idx==rails-1: direction=-1
            idx+=direction
        from collections import Counter
        counts=Counter(pattern); rails_chars=[]; pos=0
        for r in range(rails):
            rails_chars.append(list(encrypted_text[pos:pos+counts[r]])); pos+=counts[r]
        iters=[iter(c) for c in rails_chars]
        return ''.join(next(iters[r]) for r in pattern)
