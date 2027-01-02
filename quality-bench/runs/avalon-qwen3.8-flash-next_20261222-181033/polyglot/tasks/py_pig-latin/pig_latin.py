VOWELS = "aeiou"


def translate_word(word):
    if word.startswith("xr") or word.startswith("yt") or word[0] in VOWELS:
        return word + "ay"

    index = 0
    while index < len(word):
        char = word[index]
        if char in VOWELS:
            if char == "u" and index > 0 and word[index - 1] == "q":
                index += 1
            break
        if char == "y" and index > 0:
            break
        index += 1

    return word[index:] + word[:index] + "ay"


def translate(text):
    return " ".join(translate_word(word) for word in text.split())
