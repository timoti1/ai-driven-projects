def recite(start, take=1):
    def bottles(n):
        if n == 0:
            return "no more bottles", "No more bottles"
        if n == 1:
            return "1 bottle", "1 bottle"
        return f"{n} bottles", f"{n} bottles"

    def verse(n):
        num, num_c = bottles(n)
        nxt_n = n - 1
        nxt, nxt_c = bottles(nxt_n)
        lines = [
            f"{num_c} of beer on the wall, {num} of beer.",
        ]
        if n == 1:
            lines.append("Take it down and pass it around, no more bottles of beer on the wall.")
        elif n == 0:
            lines.append("Go to the store and buy some more, 99 bottles of beer on the wall.")
        else:
            lines.append(f"Take one down and pass it around, {nxt} of beer on the wall.")
        return "\n".join(lines)

    if start == 0:
        verses = [verse(0)]
    else:
        verses = [verse(n) for n in range(start, start - take, -1)]
    return verses