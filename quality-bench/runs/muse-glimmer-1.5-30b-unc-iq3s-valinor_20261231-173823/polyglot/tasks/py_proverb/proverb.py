def proverb():
    items=["nail","wooden shoe","timber","bread","butter","jam","spoon","knife","fork","plate","bowl","shelf","table","roof","wall","house","child","marriage","baby","crib","board","king","queen","country","kingdom","empire","world"]
    # Actually canonical list: nail, wooden shoe, timber, bread, butter, jam, spoon, knife, fork, plate, bowl, shelf, table, roof, wall, house, child, marriage, baby, crib, board, king, queen, country, kingdom, empire, world  (27?)
    # lines: For want of a X, the Y was lost. ... For want of a nail, the world was lost.
    lines=[]
    for i in range(len(items)-1):
        lines.append(f"For want of a {items[i]}, the {items[i+1]} was lost.")
    lines.append("For want of a nail, the world was lost.")
    return "\n".join(lines)
