class EncryptionUtils:
    def __init__(self, key): self.key=key
    def caesar_cipher(self, plaintext, shift):
        res=''
        for ch in plaintext:
            if ch.islower(): res+=chr((ord(ch)-97+shift)%26+97)
            elif ch.isupper(): res+=chr((ord(ch)-65+shift)%26+65)
            else: res+=ch
        return res
    def vigenere_cipher(self, plaintext):
        res=''; key=self.key.lower()
        for i,ch in enumerate(plaintext):
            if ch.isalpha():
                shift=ord(key[i%len(key)])-97; base=97 if ch.islower() else 65
                res+=chr((ord(ch)-base+shift)%26+base)
            else: res+=ch
        return res
    def rail_fence_cipher(self, plain_text, rails):
        if rails<=1: return plain_text
        pattern=[]; idx=0; direction=1
        for _ in range(len(plain_text)):
            pattern.append(idx)
            if idx==0: direction=1
            elif idx==rails-1: direction=-1
            idx+=direction
        rails_chars=['' for _ in range(rails)]
        for ch,r in zip(plain_text,pattern): rails_chars[r]+=ch
        return ''.join(rails_chars)
