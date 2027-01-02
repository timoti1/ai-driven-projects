import re


class StackUnderflowError(Exception):
    def __init__(self, message="Insufficient number of items in stack"):
        super().__init__(message)
        self.message = message


def evaluate(input_data):
    tokens = input_data.split()
    stack = []
    definitions = {}

    def require(count):
        if len(stack) < count:
            raise StackUnderflowError("Insufficient number of items in stack")

    def run(word_tokens, expanding=None):
        expanding = expanding or set()
        for token in word_tokens:
            upper = token.upper()
            if re.fullmatch(r"[+-]?\d+", token):
                stack.append(int(token))
            elif upper in definitions and upper not in expanding:
                run(definitions[upper], expanding | {upper})
            elif upper == "+":
                require(2)
                stack.append(stack.pop(-2) + stack.pop())
            elif upper == "-":
                require(2)
                right = stack.pop()
                stack.append(stack.pop() - right)
            elif upper == "*":
                require(2)
                right = stack.pop()
                stack.append(stack.pop() * right)
            elif upper == "/":
                require(2)
                right = stack.pop()
                left = stack.pop()
                if right == 0:
                    raise ZeroDivisionError("divide by zero")
                quotient = abs(left) // abs(right)
                stack.append(quotient if (left < 0) == (right < 0) else -quotient)
            elif upper == "DUP":
                require(1)
                stack.append(stack[-1])
            elif upper == "DROP":
                require(1)
                stack.pop()
            elif upper == "SWAP":
                require(2)
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif upper == "OVER":
                require(2)
                stack.append(stack[-2])
            else:
                raise ValueError(f"undefined operation: {token}")

    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token == ":":
            index += 1
            if index >= len(tokens):
                raise ValueError("malformed definition")
            name = tokens[index].upper()
            index += 1
            body = []
            while index < len(tokens) and tokens[index] != ";":
                body.append(tokens[index])
                index += 1
            if index >= len(tokens):
                raise ValueError("malformed definition: missing ;")
            definitions[name] = body
        else:
            run([token])
        index += 1
    return stack
