
WORDS=["no","one","two","three","four","five","six","seven","eight","nine","ten"]
def recite(start, take=1):
    out=[]
    for n in range(start, start-take, -1):
        w=WORDS[n]; color="green" if n>0 else "green"
        # singular for 1
        bottle="bottle" if n==1 else "bottles"
        if n==0:
            # not expected? handle
            out.append(f"No green bottles hanging on the wall,")
            continue
        nxt=WORDS[n-1] if n-1>=0 else "no"
        nxt_bottle="bottle" if n-1==1 else "bottles"
        out.append(f"{w.capitalize()} green {bottle} hanging on the wall,\n{w.capitalize()} green {bottle} hanging on the wall,\nAnd if one green bottle should accidentally fall,\nThere'll be {nxt} green {nxt_bottle} hanging on the wall.")
    return "\n\n".join(out)
