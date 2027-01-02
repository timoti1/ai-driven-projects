WORDS = {
    0: "no",
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
}


def _line(number):
    word = WORDS[number].capitalize()
    bottles = "bottle" if number == 1 else "bottles"
    return f"{word} green {bottles} hanging on the wall,"


def _last_line(number):
    word = WORDS[number]
    bottles = "bottle" if number == 1 else "bottles"
    return f"There'll be {word} green {bottles} hanging on the wall."


def recite_verse(start):
    return [
        _line(start),
        _line(start),
        "And if one green bottle should accidentally fall,",
        _last_line(start - 1),
    ]


def recite(start, take=1):
    results = []
    for current in range(start, start - take, -1):
        results.extend(recite_verse(current))
        if current > start - take + 1:
            results.append("")
    return results
