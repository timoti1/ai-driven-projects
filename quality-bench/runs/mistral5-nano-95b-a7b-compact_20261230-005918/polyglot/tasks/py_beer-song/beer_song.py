def recite(start, take=1):
    verses = []
    stop = max(start - take, 0)
    for number in range(start, stop, -1):
        noun = "bottle" if number == 1 else "bottles"
        if number == 1:
            verses.append(
                "1 bottle of beer on the wall, 1 bottle of beer.\n"
                "Take it down and pass it around, no more bottles of beer on the wall."
            )
        else:
            verses.append(
                f"{number} {noun} of beer on the wall, {number} {noun} of beer.\n"
                f"Take one down and pass it around, {number - 1} {('bottle' if number - 1 == 1 else 'bottles')} of beer on the wall."
            )
    if take >= start:
        verses.append(
            "No more bottles of beer on the wall, no more bottles of beer.\n"
            "Go to the store and buy some more, 99 bottles of beer on the wall."
        )
    return "\n\n".join(verses)
