def recite_verse(number):
    if number == 0:
        return [
            "No more bottles of beer on the wall, no more bottles of beer.",
            "Go to the store and buy some more, 99 bottles of beer on the wall.",
        ]
    if number == 1:
        return [
            "1 bottle of beer on the wall, 1 bottle of beer.",
            "Take it down and pass it around, no more bottles of beer on the wall.",
        ]
    if number == 2:
        return [
            "2 bottles of beer on the wall, 2 bottles of beer.",
            "Take one down and pass it around, 1 bottle of beer on the wall.",
        ]
    return [
        f"{number} bottles of beer on the wall, {number} bottles of beer.",
        f"Take one down and pass it around, {number - 1} bottles of beer on the wall.",
    ]


def recite(start, take=1):
    results = []
    for cup in range(start, start - take, -1):
        results.extend(recite_verse(cup))
        if cup > start - take + 1:
            results.append("")
    return results
