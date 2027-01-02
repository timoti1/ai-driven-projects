def translate(text):
    vowels = set("aeiou")

    def convert(word):
        lower = word.lower()
        if lower[0] in vowels or lower.startswith(("xr", "yt")):
            return word + "ay"

        # A 'qu' following only initial consonants is moved as a unit.
        qu = lower.find("qu")
        if qu >= 0 and all(char not in vowels for char in lower[:qu]):
            return word[qu + 2:] + word[:qu + 2] + "ay"

        # A y following initial consonants is the start of the remainder.
        y = lower.find("y")
        if y > 0 and all(char not in vowels for char in lower[:y]):
            return word[y:] + word[:y] + "ay"

        first_vowel = next((i for i, char in enumerate(lower) if char in vowels), len(lower))
        return word[first_vowel:] + word[:first_vowel] + "ay"

    return " ".join(convert(word) for word in text.split())
