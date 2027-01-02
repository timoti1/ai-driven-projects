import re


def answer(question):
    if not isinstance(question, str) or not question.startswith("What is ") or not question.endswith("?"):
        raise ValueError("syntax error")
    body = question[len("What is "):-1]
    number = re.compile(r"[+-]?\d+")
    match = number.match(body)
    if not match:
        raise ValueError("syntax error")
    value = int(match.group())
    position = match.end()
    operations = {
        "plus": lambda a, b: a + b,
        "minus": lambda a, b: a - b,
        "multiplied by": lambda a, b: a * b,
        "divided by": lambda a, b: a // b if a >= 0 else -((-a) // b),
    }
    while position < len(body):
        matched = False
        for operation, function in operations.items():
            prefix = " " + operation + " "
            if body.startswith(prefix, position):
                matched = True
                position += len(prefix)
                operand = number.match(body, position)
                if not operand:
                    raise ValueError("syntax error")
                value = function(value, int(operand.group()))
                position = operand.end()
                break
        if matched:
            continue
        remainder = body[position:]
        if re.match(r"\s+[A-Za-z]", remainder):
            raise ValueError("unknown operation")
        raise ValueError("syntax error")
    return value
