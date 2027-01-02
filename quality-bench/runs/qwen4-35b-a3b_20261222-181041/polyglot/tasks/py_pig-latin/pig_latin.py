import re

VOWELS = set("aeiou")


def translate(text):
    out = []
    for word in text.split():
        out.append(_pig(word.lower()))
    return " ".join(out)


def _pig(w):
    # Rule 3: consonants followed by "qu"
    for i in range(len(w)):
        if w[i] == "q" and i + 1 < len(w) and w[i + 1] == "u":
            if all(w[j] not in VOWELS and w[j] != "y" for j in range(i)):
                return w[i + 2:] + w[:i + 2] + "ay"
            break
    # Rules 1, 2, 4
    for i, ch in enumerate(w):
        if ch in VOWELS:
            return w[i:] + w[:i] + "ay"
        if ch == "y" and i > 0:
            return w[i + 1:] + w[:i + 1] + "ay"
    return w + "ay"