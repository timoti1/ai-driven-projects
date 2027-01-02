class StackUnderflowError(Exception):
    """Exception raised when Stack is not full."""

    def __init__(self, message="Insufficient number of items in stack"):
        self.message = message
        super().__init__(message)


INSUFFICIENT = "Insufficient number of items in stack"


def is_number(token):
    token = token.lstrip("-")
    if token == "":
        return False
    return token.isdigit()


def truncate_divide(a, b):
    if b == 0:
        raise ZeroDivisionError("divide by zero")
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q


def evaluate(input_data):
    if isinstance(input_data, str):
        lines = [input_data]
    else:
        lines = list(input_data)

    definitions = {}
    stack = []

    def need(n):
        if len(stack) < n:
            raise StackUnderflowError(INSUFFICIENT)

    def apply_operator(op):
        need(2)
        b = stack.pop()
        a = stack.pop()
        if op == "+":
            stack.append(a + b)
        elif op == "-":
            stack.append(a - b)
        elif op == "*":
            stack.append(a * b)
        else:
            stack.append(truncate_divide(a, b))

    def apply_stack_word(word):
        if word == "dup":
            need(1)
            stack.append(stack[-1])
        elif word == "drop":
            need(1)
            stack.pop()
        elif word == "swap":
            need(2)
            a = stack.pop()
            b = stack.pop()
            stack.append(a)
            stack.append(b)
        elif word == "over":
            need(2)
            stack.append(stack[-2])

    operators = ("+", "-", "*", "/")
    stack_words = ("dup", "drop", "swap", "over")

    def execute(token):
        if token in definitions:
            for word in definitions[token]:
                execute(word)
        elif token in operators:
            apply_operator(token)
        elif token in stack_words:
            apply_stack_word(token)
        elif is_number(token):
            stack.append(int(token))
        else:
            raise ValueError("word not defined: " + token)

    for line in lines:
        tokens = line.lower().split()
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token == ":":
                if i + 1 >= len(tokens):
                    raise ValueError("definition is missing a name")
                name = tokens[i + 1]
                if is_number(name):
                    raise ValueError("illegal operation")
                j = i + 2
                body = []
                while j < len(tokens) and tokens[j] != ";":
                    body.append(tokens[j])
                    j += 1
                if j >= len(tokens):
                    raise ValueError("definition is missing a semicolon")
                if not body:
                    raise ValueError("empty definition")
                expanded = []
                for word in body:
                    if word in definitions:
                        expanded.extend(definitions[word])
                    else:
                        expanded.append(word)
                definitions[name] = expanded
                i = j + 1
                continue
            execute(token)
            i += 1

    return stack
