def recite(start_verse, end_verse):
    animals = ("fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse")
    reactions = (
        "I don't know why she swallowed the fly. Perhaps she'll die.",
        "It wriggled and jiggled and tickled inside her.",
        "How absurd to swallow a bird!",
        "Imagine that, to swallow a cat!",
        "What a hog, to swallow a dog!",
        "Just opened her throat and swallowed a goat!",
        "I don't know how she swallowed a cow!",
        "She's dead, of course!",
    )
    if (not isinstance(start_verse, int) or not isinstance(end_verse, int)
            or not 1 <= start_verse <= end_verse <= len(animals)):
        raise ValueError("invalid verse range")

    verses = []
    for index in range(start_verse - 1, end_verse):
        animal = animals[index]
        lines = [f"I know an old lady who swallowed a {animal}.", reactions[index]]
        if index < len(animals) - 1:
            for current in range(index, 0, -1):
                caught = animals[current - 1]
                suffix = " that wriggled and jiggled and tickled inside her" if caught == "spider" else ""
                lines.append(f"She swallowed the {animals[current]} to catch the {caught}{suffix}.")
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        verses.append("\n".join(lines))
    return "\n\n".join(verses)
