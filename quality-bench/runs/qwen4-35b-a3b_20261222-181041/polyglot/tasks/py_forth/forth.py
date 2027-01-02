class StackUnderflowError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


class UndefinedOperationError(ValueError):
    pass


class UndefinedWordError(ValueError):
    pass


def evaluate(input_data):
    stack = []
    defines = {}

    tokens = []
    for line in input_data:
        tokens.extend(line.split())

    def run(words):
        i = 0
        while i < len(words):
            tok = words[i]
            i += 1
            tl = tok.lower()
            if _is_number(tok):
                stack.append(int(tok))
            elif tl == "+":
                _binop(lambda a, b: a + b)
            elif tl == "-":
                _binop(lambda a, b: a - b)
            elif tl == "*":
                _binop(lambda a, b: a * b)
            elif tl == "/":
                _binop(_div)
            elif tl == "dup":
                _underflow(1)
                stack.append(stack[-1])
            elif tl == "drop":
                _underflow(1)
                stack.pop()
            elif tl == "swap":
                _underflow(2)
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif tl == "over":
                _underflow(2)
                stack.append(stack[-2])
            elif tl in defines:
                run(defines[tl])
            else:
                raise UndefinedWordError(f"undefined operation: {tok}")

    def _div(a, b):
        if b == 0:
            raise ZeroDivisionError("divide by zero")
        q = abs(a) // abs(b)
        return q if (a >= 0) == (b >= 0) else -q

    def _underflow(n):
        if len(stack) < n:
            raise StackUnderflowError("Insufficient number of items in stack")

    def _binop(op):
        _underflow(2)
        b = stack.pop()
        a = stack.pop()
        stack.append(op(a, b))

    # parse the token stream, handling definitions
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.lower() == ":" and i + 1 < len(tokens):
            name = tokens[i + 1].lower()
            i += 2
            body = []
            while i < len(tokens) and tokens[i].lower() != ";":
                body.append(tokens[i])
                i += 1
            if i >= len(tokens):
                raise UndefinedWordError("undefined operation: missing ';'")
            defines[name] = body
            i += 1
        else:
            run([tok])
            i += 1

    return stack


def _is_number(tok):
    body = tok[1:] if tok.startswith("-") else tok
    return body.isdigit()