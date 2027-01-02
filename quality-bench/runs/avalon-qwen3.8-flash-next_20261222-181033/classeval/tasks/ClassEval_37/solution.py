class EncryptionUtils:
    """Provides encryption methods: Caesar cipher, Vigenere cipher and Rail Fence cipher."""

    def __init__(self, key):
        self.key = key

    def caesar_cipher(self, plaintext, shift):
        """Encrypts the given plaintext using the Caesar cipher."""
        shift = int(shift)
        result = []
        for ch in plaintext:
            if 'a' <= ch <= 'z':
                result.append(chr((ord(ch) - ord('a') + shift) % 26 + ord('a')))
            elif 'A' <= ch <= 'Z':
                result.append(chr((ord(ch) - ord('A') + shift) % 26 + ord('A')))
            else:
                result.append(ch)
        return ''.join(result)

    def vigenere_cipher(self, plaintext):
        """Encrypts the given plaintext using the Vigenere cipher with the stored key."""
        key = self.key if self.key else ''
        key_letters = [c for c in key if c.isalpha()]
        result = []
        key_index = 0
        for ch in plaintext:
            if ch.isalpha():
                if not key_letters:
                    result.append(ch)
                    continue
                k = key_letters[key_index % len(key_letters)].lower()
                key_index += 1
                shift = ord(k) - ord('a')
                base = ord('a') if ch.islower() else ord('A')
                result.append(chr((ord(ch.lower()) - base + shift) % 26 + base))
            else:
                result.append(ch)
        return ''.join(result)

    def rail_fence_cipher(self, plain_text, rails):
        """Encrypts the given plaintext using the Rail Fence cipher."""
        rails = int(rails)
        length = len(plain_text)
        if rails <= 1 or rails >= length or length == 0:
            return plain_text
        pattern = self._rail_fence_mark(length, rails)
        cipher_text = []
        for r in range(rails):
            for c in range(length):
                if pattern[r][c]:
                    cipher_text.append(plain_text[c])
        return ''.join(cipher_text)

    def _rail_fence_mark(self, length, rails):
        pattern = [[0] * length for _ in range(rails)]
        row = 0
        step = 1
        for col in range(length):
            pattern[row][col] = 1
            if row == 0:
                step = 1
            elif row == rails - 1:
                step = -1
            row += step
        return pattern
