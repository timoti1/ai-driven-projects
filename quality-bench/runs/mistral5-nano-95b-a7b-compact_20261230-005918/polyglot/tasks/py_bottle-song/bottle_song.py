def recite(start, take=1):
    words = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    verses = []
    for number in range(start, max(start - take, 0), -1):
        word = words[number]
        noun = "bottle" if number == 1 else "bottles"
        remaining = number - 1
        remaining_word = words[remaining]
        remaining_noun = "bottle" if remaining == 1 else "bottles"
        verses.append(
            f"{word.capitalize()} green {noun} hanging on the wall,\n"
            f"{word.capitalize()} green {noun} hanging on the wall,\n"
            f"And if one green bottle should accidentally fall,\n"
            f"There'll be {remaining_word} green {remaining_noun} hanging on the wall."
        )
    return "\n\n".join(verses)
