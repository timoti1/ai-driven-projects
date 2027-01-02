def proverb(*args, qualifier=None):
    words = list(args)
    if len(args) == 1 and isinstance(args[0], (list, tuple)):
        words = list(args[0])

    lines = []
    for index in range(len(words) - 1):
        lines.append(
            f"For want of a {words[index]} the {words[index + 1]} was lost."
        )
    if words:
        prefix = f"{qualifier} " if qualifier else ""
        lines.append(f"And all for the want of a {prefix}{words[0]}.")
    return lines


recite = proverb
