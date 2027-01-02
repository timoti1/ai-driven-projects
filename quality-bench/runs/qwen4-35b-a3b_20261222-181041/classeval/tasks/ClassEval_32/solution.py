class DecryptionUtils:
    """
    This is a class that provides methods for decryption, including the Caesar cipher, Vigenere cipher, and Rail Fence cipher.
    """

    def __init__(self, key):
        """
        Initializes the decryption utility with a key.
        """
        self.key = key

    def caesar_decipher(self, ciphertext, shift):
        """
        Deciphers the given ciphertext using the Caesar cipher.
        """
        result = []
        for ch in ciphertext:
            if ch.isalpha():
                base = ord('a') if ch.islower() else ord('A')
                result.append(chr(base + (ord(ch) - base - shift) % 26))
            else:
                result.append(ch)
        return ''.join(result)

    def vigenere_decipher(self, ciphertext):
        """
        Deciphers the given ciphertext using the Vigenere cipher.
        """
        result = []
        k = 0
        for ch in ciphertext:
            if ch.isalpha():
                base = ord('a') if ch.islower() else ord('A')
                shift = ord(self.key[k % len(self.key)].lower()) - ord('a')
                result.append(chr(base + (ord(ch) - base - shift) % 26))
                k += 1
            else:
                result.append(ch)
        return ''.join(result)

    def rail_fence_decipher(self, encrypted_text, rails):
        """
        Deciphers the given ciphertext using the Rail Fence cipher.
        """
        if rails < 2 or rails >= len(encrypted_text):
            return encrypted_text
        pattern = []
        idx = 0
        step = 1
        for _ in range(len(encrypted_text)):
            pattern.append(idx)
            if idx == 0:
                step = 1
            elif idx == rails - 1:
                step = -1
            idx += step
        buckets = [[] for _ in range(rails)]
        start = 0
        for rail in range(rails):
            count = pattern.count(rail)
            buckets[rail] = list(encrypted_text[start:start + count])
            start += count
        iterators = [iter(b) for b in buckets]
        result = [next(iterators[rail]) for rail in pattern]
        return ''.join(result)