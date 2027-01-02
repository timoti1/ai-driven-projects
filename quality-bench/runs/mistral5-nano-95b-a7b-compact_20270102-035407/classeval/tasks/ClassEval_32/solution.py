class DecryptionUtils:
    def __init__(self, key):
        self.key = key

    @staticmethod
    def _shift_char(char, shift):
        if char.isupper():
            return chr((ord(char) - ord('A') - shift) % 26 + ord('A'))
        if char.islower():
            return chr((ord(char) - ord('a') - shift) % 26 + ord('a'))
        return char

    def caesar_decipher(self, ciphertext, shift):
        return ''.join(self._shift_char(char, shift) for char in ciphertext)

    def vigenere_decipher(self, ciphertext):
        result = []
        key_index = 0
        key_letters = [char for char in self.key if char.isalpha()]
        for char in ciphertext:
            if not char.isalpha() or not key_letters:
                result.append(char)
                continue
            key_char = key_letters[key_index % len(key_letters)]
            key_index += 1
            shift = ord(key_char.lower()) - ord('a')
            result.append(self._shift_char(char, shift))
        return ''.join(result)

    def rail_fence_decipher(self, encrypted_text, rails):
        if rails <= 1 or len(encrypted_text) <= rails:
            return encrypted_text
        pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
        indices = [pattern[i % len(pattern)] for i in range(len(encrypted_text))]
        counts = [indices.count(rail) for rail in range(rails)]
        rail_strings = []
        position = 0
        for count in counts:
            rail_strings.append(encrypted_text[position:position + count])
            position += count
        offsets = [0] * rails
        result = []
        for rail in indices:
            result.append(rail_strings[rail][offsets[rail]])
            offsets[rail] += 1
        return ''.join(result)
