class EncryptionUtils:

    def __init__(self, key):
        self.key = key

    def caesar_cipher(self, plaintext, shift):
        """
        Encrypts the given plaintext using the Caesar cipher.
        """
        result = []
        for ch in plaintext:
            if ch.isalpha():
                base = ord('a') if ch.islower() else ord('A')
                result.append(chr(base + (ord(ch) - base + shift) % 26))
            else:
                result.append(ch)
        return ''.join(result)

    def vigenere_cipher(self, plaintext):
        """
        Encrypts the given plaintext using the Vigenere cipher.
        """
        result = []
        k = 0
        for ch in plaintext:
            if ch.isalpha():
                base = ord('a') if ch.islower() else ord('A')
                shift = ord(self.key[k % len(self.key)].lower()) - ord('a')
                result.append(chr(base + (ord(ch) - base + shift) % 26))
                k += 1
            else:
                result.append(ch)
        return ''.join(result)

    def rail_fence_cipher(self, plain_text, rails):
        """
        Encrypts the given plaintext using the Rail Fence cipher.
        """
        if rails < 2 or rails >= len(plain_text):
            return plain_text
        pattern = []
        idx = 0
        step = 1
        for _ in range(len(plain_text)):
            pattern.append(idx)
            if idx == 0:
                step = 1
            elif idx == rails - 1:
                step = -1
            idx += step
        buckets = [[] for _ in range(rails)]
        for rail, ch in zip(pattern, plain_text):
            buckets[rail].append(ch)
        return ''.join(''.join(bucket) for bucket in buckets)