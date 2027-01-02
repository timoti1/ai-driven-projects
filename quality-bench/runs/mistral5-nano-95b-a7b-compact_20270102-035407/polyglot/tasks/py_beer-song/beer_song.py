def recite(start, take=1):
    if not isinstance(start, int) or not isinstance(take, int):
        raise ValueError("start and take must be integers")
    if not 1 <= start <= 99 or take < 1 or start - take + 1 < 1:
        raise ValueError("invalid verse range")

    def bottles(n):
        if n == 0:
            return "no more bottles of beer"
        return f"{n} bottle{'s' if n != 1 else ''} of beer"

    verses = []
    for n in range(start, start - take, -1):
        following = n - 1
        action = "Take it down" if n == 1 else "Take one down"
        verses.append(
            f"{bottles(n).capitalize()} on the wall, {bottles(n)}.\n"
            f"{action} and pass it around, {bottles(following)} on the wall."
        )
    verses.append(
        "No more bottles of beer on the wall, no more bottles of beer.\n"
        "Go to the store and buy some more, 99 bottles of beer on the wall."
    )
    return "\n\n".join(verses)
