def recite(start_verse, end_verse):
    animals=["fly","spider","bird","cat","dog","goat","cow","horse"]
    second={1:"I don't know why she swallowed the fly. Perhaps she'll die.",
    2:"It wriggled and jiggled and tickled inside her.",
    3:"How absurd to swallow a bird!",
    4:"Imagine that, to swallow a cat!",
    5:"What a hog, to swallow a dog!",
    6:"Just opened her throat and swallowed a goat!",
    7:"I don't know how she swallowed a cow!",
    8:"She's dead, of course!"}
    verses=[]
    for n in range(start_verse,end_verse+1):
        if n==8:
            verses.append("I know an old lady who swallowed a horse.\nShe's dead, of course!")
            continue
        lines=[f"I know an old lady who swallowed a {animals[n-1]}."]
        if n==1:
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        else:
            lines.append(second[n])
            for k in range(n,1,-1):
                if k==3:
                    lines.append("She swallowed the bird to catch the spider that wriggled and jiggled and tickled inside her.")
                elif k==2:
                    lines.append("She swallowed the spider to catch the fly.")
                else:
                    lines.append(f"She swallowed the {animals[k-1]} to catch the {animals[k-2]}.")
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        verses.append("\n".join(lines))
    return "\n\n".join(verses)
