
class EncryptionUtils:
    def __init__(self, key): self.key=key
    def caesar_cipher(self, plaintext, shift):
        return ''.join(chr((ord(c)-97+shift)%26+97) if c.islower() else chr((ord(c)-65+shift)%26+65) if c.isupper() else c for c in plaintext)
    def vigenere_cipher(self, plaintext):
        res=''
        for i,c in enumerate(plaintext):
            if c.isalpha():
                k=self.key[i%len(self.key)].lower(); base=ord('a') if c.islower() else ord('A')
                res+=chr((ord(c)-base+(ord(k)-97))%26+base)
            else: res+=c
        return res
    def rail_fence_cipher(self, plain_text, rails):
        if rails<=1: return plain_text
        rows=[[] for _ in range(rails)]; row=0; step=1
        for c in plain_text:
            rows[row].append(c)
            if row==0: step=1
            elif row==rails-1: step=-1
            row+=step
        return ''.join(''.join(r) for r in rows)
