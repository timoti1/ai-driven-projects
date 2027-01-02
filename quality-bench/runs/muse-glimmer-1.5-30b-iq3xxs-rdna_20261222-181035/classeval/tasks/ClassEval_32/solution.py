
class DecryptionUtils:
    def __init__(self, key): self.key=key
    def caesar_decipher(self, ciphertext, shift):
        return ''.join(chr((ord(c)-97-shift)%26+97) if c.isalpha() and c.islower() else chr((ord(c)-65-shift)%26+65) if c.isalpha() else c for c in ciphertext)
    def vigenere_decipher(self, ciphertext):
        res=''
        for i,c in enumerate(ciphertext):
            if c.isalpha():
                k=self.key[i%len(self.key)].lower()
                base=ord('a') if c.islower() else ord('A')
                res+=chr((ord(c)-base-(ord(k)-97))%26+base)
            else: res+=c
        return res
    def rail_fence_decipher(self, encrypted_text, rails):
        if rails<=1: return encrypted_text
        pattern=[]; row=0; step=1
        for _ in range(len(encrypted_text)):
            pattern.append(row)
            if row==0: step=1
            elif row==rails-1: step=-1
            row+=step
        rails_data=[[] for _ in range(rails)]
        idx=0
        for r in range(rails):
            cnt=pattern.count(r)
            rails_data[r]=list(encrypted_text[idx:idx+cnt]); idx+=cnt
        counters=[0]*rails; out=[]
        for r in pattern:
            out.append(rails_data[r][counters[r]]); counters[r]+=1
        return ''.join(out)
