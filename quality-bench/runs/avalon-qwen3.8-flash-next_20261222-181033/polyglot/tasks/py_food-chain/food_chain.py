ANIMALS = [
    "fly",
    "spider",
    "bird",
    "cat",
    "dog",
    "goat",
    "cow",
    "horse",
]

SECOND_LINE = {
    "fly": "",
    "spider": "It wriggled and jiggled and tickled inside her.",
    "bird": "How absurd to swallow a bird!",
    "cat": "Imagine that, to swallow a cat!",
    "dog": "What a hog, to swallow a dog!",
    "goat": "Just opened her throat and swallowed a goat!",
    "cow": "I don't know how she swallowed a cow!",
    "horse": "She's dead, of course!",
}

SPIDER_TAIL = " that wriggled and jiggled and tickled inside her"


def verse(number):
    animal = ANIMALS[number - 1]
    lines = [f"I know an old lady who swallowed a {animal}."]
    if SECOND_LINE[animal]:
        lines.append(SECOND_LINE[animal])
    if animal == "horse":
        return lines
    for index in range(number - 1, 0, -1):
        swallower = ANIMALS[index]
        prey = ANIMALS[index - 1]
        suffix = SPIDER_TAIL if prey == "spider" else ""
        lines.append(f"She swallowed the {swallower} to catch the {prey}{suffix}.")
    lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
    return lines


def recite(start_verse, end_verse):
    lines = []
    for number in range(start_verse, end_verse + 1):
        if lines:
            lines.append("")
        lines.extend(verse(number))
    return lines
