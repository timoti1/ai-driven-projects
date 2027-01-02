def recite(start,take=1):
    def verse(n):
        def txt(k):
            if k==0: return "no more bottles"
            if k==1: return "1 bottle"
            return f"{k} bottles"
        first=f"{txt(n).capitalize()} of beer on the wall, {txt(n)} of beer."
        if n==0: second="Go to the store and buy some more, 99 bottles of beer on the wall."
        elif n==1: second="Take one down and pass it around, no more bottles of beer on the wall."
        else: second=f"Take one down and pass it around, {txt(n-1)} of beer on the wall."
        return first+"\n"+second
    return "\n\n".join(verse(n) for n in range(start,start-take,-1))
