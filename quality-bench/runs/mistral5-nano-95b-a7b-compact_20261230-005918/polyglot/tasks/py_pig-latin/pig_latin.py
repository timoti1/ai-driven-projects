def translate(text):
    return " ".join(_translate_word(word) if word else "" for word in text.split(" "))


def _translate_word(word):
    lower = word.lower()
    if lower.startswith(("xr", "yt")) or lower[0] in "aeiou":
        return word + "ay"
    for qu_index in range(len(lower) - 1):
        if (lower.startswith("qu", qu_index)
                and all(char not in "aeiouy" for char in lower[:qu_index])):
            return word[qu_index + 2:] + word[:qu_index + 2] + "ay"
    index = 0
    while index < len(lower) and lower[index] not in "aeiouy":
        index += 1
    if index < len(lower) and lower[index] == "y":
        return word[index:] + word[:index] + "ay"
    if index == len(lower):
        return word + "ay"
    return word[index:] + word[:index] + "ay"
