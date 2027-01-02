class DecryptionUtils:
    """Caesar, Vigenere, and rail-fence decryption."""

    def __init__(self, key):
        self.key = key

    @staticmethod
    def _shift_char(char, amount):
        if "a" <= char <= "z":
            return chr((ord(char) - ord("a") - amount) % 26 + ord("a"))
        if "A" <= char <= "Z":
            return chr((ord(char) - ord("A") - amount) % 26 + ord("A"))
        return char

    def caesar_decipher(self, ciphertext, shift):
        return "".join(self._shift_char(char, shift) for char in ciphertext)

    def vigenere_decipher(self, ciphertext):
        result = []
        key_index = 0
        for char in ciphertext:
            if char.isalpha() and char.isascii():
                shift = ord(self.key[key_index % len(self.key)].lower()) - ord("a")
                result.append(self._shift_char(char, shift))
                key_index += 1
            else:
                result.append(char)
        return "".join(result)

    def rail_fence_decipher(self, encrypted_text, rails):
        if rails <= 1 or rails >= len(encrypted_text):
            return encrypted_text
        pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
        pattern = (pattern * (len(encrypted_text) // len(pattern) + 1))[:len(encrypted_text)]
        result = [""] * len(encrypted_text)
        position = 0
        for rail in range(rails):
            for index, value in enumerate(pattern):
                if value == rail:
                    result[index] = encrypted_text[position]
                    position += 1
        return "".join(result)
