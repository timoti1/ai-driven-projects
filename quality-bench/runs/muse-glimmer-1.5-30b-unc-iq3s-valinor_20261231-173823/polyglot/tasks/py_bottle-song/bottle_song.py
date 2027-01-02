def recite(start, take=1):
    words={1:"One",2:"Two",3:"Three",4:"Four",5:"Five",6:"Six",7:"Seven",8:"Eight",9:"Nine",10:"Ten",11:"Eleven",12:"Twelve"}
    def phrase(n,cap=False):
        if n==0: return "no green bottles"
        w=words[n]; w=w.capitalize() if cap else w.lower()
        return f"{w} green bottle" + ("" if n==1 else "s")
    verses=[]
    for n in range(start, start-take, -1):
        verses.append(f"{phrase(n,True)} hanging on the wall,\n{phrase(n,True)} hanging on the wall,\nAnd if one green bottle should accidentally fall,\nThere'll be {phrase(n-1)} hanging on the wall.")
    return "\n\n".join(verses)
