class EncryptionUtils:
    def __init__(self, key):
        self.key = key

    @staticmethod
    def _shift_char(char, shift):
        if char.isupper():
            return chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
        if char.islower():
            return chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
        return char

    def caesar_cipher(self, plaintext, shift):
        return ''.join(self._shift_char(char, shift) for char in plaintext)

    def vigenere_cipher(self, plaintext):
        result = []
        key_index = 0
        key_letters = [char for char in self.key if char.isalpha()]
        for char in plaintext:
            if not char.isalpha() or not key_letters:
                result.append(char)
                continue
            key_char = key_letters[key_index % len(key_letters)]
            key_index += 1
            shift = ord(key_char.lower()) - ord('a')
            result.append(self._shift_char(char, shift))
        return ''.join(result)

    def rail_fence_cipher(self, plain_text, rails):
        if rails <= 1 or len(plain_text) <= rails:
            return plain_text
        pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
        rows = [[] for _ in range(rails)]
        for i, char in enumerate(plain_text):
            rows[pattern[i % len(pattern)]].append(char)
        return ''.join(''.join(row) for row in rows)
