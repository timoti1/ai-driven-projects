
def recite(start, take=1):
    def verse(n):
        if n==0:
            return "No more bottles of beer on the wall, no more bottles of beer.\nGo to the store and buy some more, 99 bottles of beer on the wall."
        bottles = "bottle" if n==1 else "bottles"
        nxt = "no more" if n-1==0 else str(n-1)
        nxt_b = "bottle" if n-1==1 else "bottles"
        return f"{n} {bottles} of beer on the wall, {n} {bottles} of beer.\nTake one down and pass it around, {nxt} {nxt_b} of beer on the wall."
    return "\n\n".join(verse(n) for n in range(start, start-take, -1))
