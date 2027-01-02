def recite(start, take=1):
    if not isinstance(start, int) or not isinstance(take, int):
        raise ValueError("start and take must be integers")
    if not 1 <= start <= 10 or take < 1 or start - take + 1 < 1:
        raise ValueError("invalid verse range")

    words = {
        0: "no", 1: "one", 2: "two", 3: "three", 4: "four",
        5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
        10: "Ten",
    }

    def bottles(n):
        return f"{words[n]} green bottle{'s' if n != 1 else ''}"

    verses = []
    for n in range(start, start - take, -1):
        line = bottles(n).capitalize()
        remaining = bottles(n - 1)
        verses.append(
            f"{line} hanging on the wall,\n"
            f"{line} hanging on the wall,\n"
            f"And if one green bottle should accidentally fall,\n"
            f"There'll be {remaining} hanging on the wall."
        )
    return "\n\n".join(verses)
