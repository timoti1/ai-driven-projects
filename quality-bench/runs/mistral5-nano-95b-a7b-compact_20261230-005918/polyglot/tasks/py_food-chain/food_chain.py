def recite(start_verse, end_verse):
    animals = ["fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"]
    introductions = {
        "spider": "It wriggled and jiggled and tickled inside her.",
        "bird": "How absurd to swallow a bird!",
        "cat": "Imagine that, to swallow a cat!",
        "dog": "What a hog, to swallow a dog!",
        "goat": "Just opened her throat and swallowed a goat!",
        "cow": "I don't know how she swallowed a cow!",
        "horse": "She's dead, of course!",
    }
    verses = []
    for index in range(start_verse - 1, end_verse):
        animal = animals[index]
        lines = [f"I know an old lady who swallowed a {animal}."]
        if animal in introductions:
            lines.append(introductions[animal])
        if animal != "horse":
            for previous in range(index - 1, -1, -1):
                caught = animals[previous + 1]
                target = animals[previous]
                description = " that wriggled and jiggled and tickled inside her" if target == "spider" else ""
                lines.append(f"She swallowed the {caught} to catch the {target}{description}.")
        if animal != "horse":
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        verses.append("\n".join(lines))
    return "\n\n".join(verses)
