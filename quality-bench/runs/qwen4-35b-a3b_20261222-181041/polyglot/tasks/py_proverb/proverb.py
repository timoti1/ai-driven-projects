def proverb(*things, qualifier=""):
    if not things:
        return []
    lines = []
    for i in range(len(things) - 1):
        if qualifier:
            lines.append(f"For want of a {qualifier} {things[i]} the {things[i + 1]} was lost.")
        else:
            lines.append(f"For want of a {things[i]} the {things[i + 1]} was lost.")
    if qualifier:
        lines.append(f"And all for the want of a {qualifier} {things[0]}.")
    else:
        lines.append(f"And all for the want of a {things[0]}.")
    return lines