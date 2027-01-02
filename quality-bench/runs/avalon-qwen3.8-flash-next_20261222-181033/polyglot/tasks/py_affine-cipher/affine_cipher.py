from math import gcd

LETTERS = 'abcdefghijklmnopqrstuvwxyz'


def _validate(a):
    if gcd(a, 26) != 1:
        raise ValueError("a and m must be coprime.")


def encode(plain_text, a, b):
    _validate(a)
    result = []
    for char in plain_text.lower():
        if char.isalnum():
            if char.isdigit():
                result.append(char)
            else:
                index = LETTERS.index(char)
                result.append(LETTERS[(index * a + b) % 26])
        else:
            continue
    text = ''.join(result)
    return ' '.join(
        text[index:index + 5] for index in range(0, len(text), 5)
    )


def decode(ciphered_text, a, b):
    _validate(a)
    inverse = pow(a, -1, 26)
    result = []
    for char in ciphered_text:
        if char.isalnum():
            if char.isdigit():
                result.append(char)
            else:
                index = LETTERS.index(char)
                result.append(LETTERS[((index - b) * inverse) % 26])
    return ''.join(result)
