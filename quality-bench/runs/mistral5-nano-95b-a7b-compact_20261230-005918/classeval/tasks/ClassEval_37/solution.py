class EncryptionUtils:
    """Encryption counterparts to the decryption utilities."""

    def __init__(self, key):
        self.key = key

    @staticmethod
    def _shift_char(char, amount):
        if "a" <= char <= "z":
            return chr((ord(char) - ord("a") + amount) % 26 + ord("a"))
        if "A" <= char <= "Z":
            return chr((ord(char) - ord("A") + amount) % 26 + ord("A"))
        return char

    def caesar_cipher(self, plaintext, shift):
        return "".join(self._shift_char(char, shift) for char in plaintext)

    def vigenere_cipher(self, plaintext):
        result = []
        key_index = 0
        for char in plaintext:
            if char.isalpha() and char.isascii():
                shift = ord(self.key[key_index % len(self.key)].lower()) - ord("a")
                result.append(self._shift_char(char, shift))
                key_index += 1
            else:
                result.append(char)
        return "".join(result)

    def rail_fence_cipher(self, plain_text, rails):
        if rails <= 1 or rails >= len(plain_text):
            return plain_text
        pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
        pattern = (pattern * (len(plain_text) // len(pattern) + 1))[:len(plain_text)]
        return "".join(
            "".join(plain_text[index] for index, value in enumerate(pattern) if value == rail)
            for rail in range(rails)
        )
