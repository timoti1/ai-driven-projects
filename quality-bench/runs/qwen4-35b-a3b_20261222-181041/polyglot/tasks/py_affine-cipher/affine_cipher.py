import math


class AffineCipherError(ValueError):
    pass


def encode(plain_text, a, b):
    if math.gcd(a, 26) != 1:
        raise AffineCipherError(f"a and m must be coprime, gcd({a}, 26) = {math.gcd(a, 26)}")
    letters = [c for c in plain_text if c.isalpha()]
    encoded = [chr(ord('a') + (a * (ord(c.lower()) - ord('a')) + b) % 26) for c in letters]
    return ' '.join(''.join(encoded[i:i + 5]) for i in range(0, len(encoded), 5))


def decode(ciphered_text, a, b):
    if math.gcd(a, 26) != 1:
        raise AffineCipherError(f"a and m must be coprime, gcd({a}, 26) = {math.gcd(a, 26)}")
    a_inv = None
    for i in range(1, 26):
        if (a * i) % 26 == 1:
            a_inv = i
            break
    letters = [c for c in ciphered_text if c.isalpha()]
    decoded = [chr(ord('a') + (a_inv * (ord(c.lower()) - ord('a')) - b) % 26) for c in letters]
    return ' '.join(''.join(decoded[i:i + 5]) for i in range(0, len(decoded), 5))