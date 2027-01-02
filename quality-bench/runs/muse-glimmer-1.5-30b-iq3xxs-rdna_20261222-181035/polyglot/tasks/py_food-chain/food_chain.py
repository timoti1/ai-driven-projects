
ANIMALS=[
 ("fly",""),
 ("spider","It wriggled and jiggled and tickled inside her."),
 ("bird","How absurd to swallow a bird!"),
 ("cat","Imagine that, to swallow a cat!"),
 ("dog","What a hog, to swallow a dog!"),
 ("goat","Just opened her throat and swallowed a goat!"),
 ("cow","I don't know how she swallowed a cow!"),
 ("horse","She only swallowed the horse!\nShe'd never do it again!"),
]
def recite(start_verse, end_verse):
    verses=[]
    for idx in range(start_verse-1, end_verse):
        name,extra=ANIMALS[idx]
        lines=[f"I know an old lady who swallowed a {name}."]
        if extra: lines.append(extra)
        # swallow chain down to fly, except horse special?
        if idx==len(ANIMALS)-1:
            lines.append("She only swallowed the horse!")
            lines.append("She'd never do it again!")
        else:
            for j in range(idx,0,-1):
                prev=ANIMALS[j-1][0]
                suffix=""
                if j-1==1: # spider: add wriggled clause
                    suffix=" that wriggled and jiggled and tickled inside her"
                lines.append(f"She swallowed the {ANIMALS[j][0]} to catch the {prev}{suffix}.")
            lines.append("I don't know why she swallowed the fly. Perhaps she'll die.")
        verses.append("\n".join(lines))
    return "\n\n".join(verses)
