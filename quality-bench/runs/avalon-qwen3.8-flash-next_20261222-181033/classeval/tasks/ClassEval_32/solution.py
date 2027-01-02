class DecryptionUtils:
    """
    This is a class that provides methods for decryption, including the Caesar cipher, Vigenere cipher, and Rail Fence cipher.
    """

    def __init__(self, key):
        """
        Initializes the decryption utility with a key.
        :param key: The key to use for decryption,str.
        """
        self.key = key

    def caesar_decipher(self, ciphertext, shift):
        """
        Deciphers the given ciphertext using the Caesar cipher
        :param ciphertext: The ciphertext to decipher,str.
        :param shift: The shift to use for decryption,int.
        :return: The deciphered plaintext,str.
        >>> d = DecryptionUtils('key')
        >>> d.caesar_decipher('ifmmp', 1)
        'hello'

        """
        shift = int(shift)
        result = []
        for ch in ciphertext:
            if 'a' <= ch <= 'z':
                result.append(chr((ord(ch) - ord('a') - shift) % 26 + ord('a')))
            elif 'A' <= ch <= 'Z':
                result.append(chr((ord(ch) - ord('A') - shift) % 26 + ord('A')))
            else:
                result.append(ch)
        return ''.join(result)

    def vigenere_decipher(self, ciphertext):
        """
        Deciphers the given ciphertext using the Vigenere cipher
        :param ciphertext: The ciphertext to decipher,str.
        :return: The deciphered plaintext,str.
        >>> d = DecryptionUtils('key')
        >>> d.vigenere_decipher('ifmmp')
        'ybocl'

        """
        key = self.key if self.key else ''
        key_letters = [c for c in key if c.isalpha()]
        result = []
        key_index = 0
        for ch in ciphertext:
            if ch.isalpha():
                if not key_letters:
                    result.append(ch)
                    continue
                k = key_letters[key_index % len(key_letters)].lower()
                key_index += 1
                shift = ord(k) - ord('a')
                base = ord('a') if ch.islower() else ord('A')
                result.append(chr((ord(ch.lower()) - base - shift) % 26 + base))
            else:
                result.append(ch)
        return ''.join(result)

    def rail_fence_decipher(self, encrypted_text, rails):
        """
        Deciphers the given ciphertext using the Rail Fence cipher
        :param encrypted_text: The ciphertext to decipher,str.
        :param rails: The number of rails to use for decryption,int.
        :return: The deciphered plaintext,str.
        >>> d = DecryptionUtils('key')
        >>> d.rail_fence_decipher('Hoo!el,Wrdl l', 3)
        'Hello, World!'

        """
        rails = int(rails)
        length = len(encrypted_text)
        if rails <= 1 or rails >= length or length == 0:
            return encrypted_text

        # mark the zigzag pattern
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

        grid = [[None] * length for _ in range(rails)]
        index = 0
        for r in range(rails):
            for c in range(length):
                if pattern[r][c]:
                    grid[r][c] = encrypted_text[index]
                    index += 1

        result = []
        row = 0
        step = 1
        for col in range(length):
            result.append(grid[row][col])
            if row == 0:
                step = 1
            elif row == rails - 1:
                step = -1
            row += step
        return ''.join(result)
