OP_WORDS = ("plus", "minus", "multiplied", "divided")


def _apply(op, a, b):
    if op == "plus":
        return a + b
    if op == "minus":
        return a - b
    if op == "multiplied":
        return a * b
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return int(a / b)


def answer(question):
    text = question.strip()
    if text.endswith("?"):
        text = text[:-1].strip()
    tokens = text.split()

    if len(tokens) < 2 or tokens[0] != "What" or tokens[1] != "is":
        raise ValueError("syntax error")
    tokens = tokens[2:]

    if not tokens:
        raise ValueError("syntax error")

    def to_number(token):
        try:
            return int(token)
        except ValueError:
            return None

    value = to_number(tokens[0])
    if value is None:
        if tokens[0] in OP_WORDS:
            raise ValueError("syntax error")
        raise ValueError("syntax error")

    index = 1
    while index < len(tokens):
        token = tokens[index]
        if token not in OP_WORDS:
            if token[0:1].isdigit() or token == "by":
                raise ValueError("syntax error")
            if not token[0:1].isalpha():
                raise ValueError("syntax error")
            raise ValueError("unknown operation")
        op = token
        index += 1
        if op in ("multiplied", "divided"):
            if index < len(tokens) and tokens[index] == "by":
                index += 1
            else:
                raise ValueError("syntax error")
        if index >= len(tokens):
            raise ValueError("syntax error")
        operand = to_number(tokens[index])
        if operand is None:
            if tokens[index] in OP_WORDS or tokens[index] == "by":
                raise ValueError("syntax error")
            raise ValueError("unknown operation")
        value = _apply(op, value, operand)
        index += 1

    return value
