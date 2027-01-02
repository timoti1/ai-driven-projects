import re

OPS = {
    "plus": "+",
    "minus": "-",
    "multiplied": "*",
    "divided": "/",
}


def answer(question):
    q = question.strip()
    if not q.startswith("What is ") or not q.endswith("?"):
        raise ValueError("syntax error")
    body = q[len("What is "):-1].strip()
    if not body:
        raise ValueError("syntax error")

    tokens = body.split()
    if not tokens:
        raise ValueError("syntax error")

    def is_number(tok):
        return re.fullmatch(r"-?\d+", tok) is not None

    if not is_number(tokens[0]):
        raise ValueError("syntax error")

    result = int(tokens[0])
    i = 1
    while i < len(tokens):
        op = tokens[i]
        if op not in OPS:
            if op == "by":
                raise ValueError("syntax error")
            raise ValueError("unknown operation")
        if op in ("multiplied", "divided"):
            if i + 1 >= len(tokens) or tokens[i + 1] != "by":
                raise ValueError("syntax error")
            i += 1
        if i + 1 >= len(tokens) or not is_number(tokens[i + 1]):
            raise ValueError("syntax error")
        value = int(tokens[i + 1])
        opch = OPS[op]
        if opch == "+":
            result += value
        elif opch == "-":
            result -= value
        elif opch == "*":
            result *= value
        else:
            if value == 0:
                raise ValueError("division by zero")
            result = int(result / value) if (result >= 0) == (value >= 0) else -int(-result // value)
        i += 2

    return result