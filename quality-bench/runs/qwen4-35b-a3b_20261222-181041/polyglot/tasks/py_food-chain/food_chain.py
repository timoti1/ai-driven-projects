ANIMALS = ["fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"]

REACTIONS = {
    "spider": "It wriggled and jiggled and tickled inside her.",
    "bird": "How absurd to swallow a bird!",
    "cat": "Imagine that, to swallow a cat!",
    "dog": "What a hog, to swallow a dog!",
    "goat": "Just opened her throat and swallowed a goat!",
    "cow": "I don't know how she swallowed a cow!",
    "horse": "She's dead, of course!",
}


def recite(start_verse, end_verse):
    return [verse(n) for n in range(start_verse - 1, end_verse)]


def verse(n):
    animal = ANIMALS[n]
    lines = [f"I know an old lady who swallowed a {animal}."]
    if animal == "horse":
        lines.append(REACTIONS["horse"])
        return "\n".join(lines)

    if animal == "fly":
        lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        return "\n".join(lines)

    lines.append(REACTIONS[animal])
    for i in range(n, 0, -1):
        big = ANIMALS[i]
        small = ANIMALS[i - 1]
        if small == "spider":
            lines.append(
                f"She swallowed the {big} to catch the spider that wriggled and jiggled and tickled inside her."
            )
        else:
            lines.append(f"She swallowed the {big} to catch the {small}.")
    lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
    return "\n".join(lines)