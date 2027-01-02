NAMES = [
    "no", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
    "Eight", "Nine", "Ten",
]


def _bottles(n):
    if n == 0:
        return "No more bottles", "no more bottles"
    name = NAMES[n]
    plural = "bottles" if n != 1 else "bottle"
    return f"{name} green {plural}", f"{name.lower()} green {plural}"


def recite(start, take=1):
    verses = []
    for n in range(start, start - take, -1):
        cur_cap, cur = _bottles(n)
        nxt_cap, nxt = _bottles(n - 1)
        lines = [
            f"{cur_cap} hanging on the wall,",
            f"{cur_cap} hanging on the wall,",
            "And if one green bottle should accidentally fall,",
            f"There'll be {nxt} hanging on the wall.",
        ]
        verses.append("\n".join(lines))
    return verses