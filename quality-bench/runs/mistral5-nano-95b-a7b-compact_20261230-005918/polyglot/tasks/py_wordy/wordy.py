import re


def answer(question):
    match = re.fullmatch(r"What is (-?\d+)(?: (.*))?\?", question)
    if not match:
        raise ValueError("syntax error")
    value = int(match.group(1))
    body = match.group(2)
    if body is None:
        return value
    operations = {
        "plus": lambda a, b: a + b,
        "minus": lambda a, b: a - b,
        "multiplied by": lambda a, b: a * b,
        "divided by": lambda a, b: _divide(a, b),
    }
    position = 0
    while position < len(body):
        operation = None
        for name in sorted(operations, key=len, reverse=True):
            if body.startswith(name + " ", position):
                operation = name
                position += len(name) + 1
                break
        if operation is None:
            raise ValueError("unknown operation")
        number = re.match(r"-?\d+", body[position:])
        if not number:
            raise ValueError("syntax error")
        right = int(number.group())
        position += len(number.group())
        value = operations[operation](value, right)
        if position < len(body):
            if body[position] != " ":
                raise ValueError("syntax error")
            position += 1
    return value


def _divide(a, b):
    if b == 0:
        raise ValueError("division by zero")
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient
