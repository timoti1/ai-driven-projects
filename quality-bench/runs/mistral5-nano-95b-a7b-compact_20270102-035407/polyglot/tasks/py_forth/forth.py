class StackUnderflowError(Exception):
    pass


def evaluate(input_data):
    stack = []
    words = {}

    def require(count):
        if len(stack) < count:
            raise StackUnderflowError("Insufficient number of items in stack")

    def execute(tokens):
        i = 0
        while i < len(tokens):
            token = tokens[i]
            upper = token.upper()
            if upper == ":":
                try:
                    end = tokens.index(";", i + 1)
                except ValueError:
                    raise ValueError("definition must end with ;")
                if end == i + 1 or end == i + 2:
                    raise ValueError("invalid definition")
                name = tokens[i + 1].upper()
                words[name] = tokens[i + 2:end]
                i = end + 1
                continue
            if token == ";":
                raise ValueError("unexpected ;")
            try:
                value = int(token, 10)
            except ValueError:
                if upper in words:
                    execute(words[upper])
                elif upper == "+":
                    require(2)
                    stack.append(stack.pop(-2) + stack.pop())
                elif upper == "-":
                    require(2)
                    right = stack.pop()
                    stack.append(stack.pop() - right)
                elif upper == "*":
                    require(2)
                    stack.append(stack.pop(-2) * stack.pop())
                elif upper == "/":
                    require(2)
                    right = stack.pop()
                    left = stack.pop()
                    if right == 0:
                        raise ZeroDivisionError("divide by zero")
                    quotient = abs(left) // abs(right)
                    stack.append(quotient if (left >= 0) == (right >= 0) else -quotient)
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
            else:
                stack.append(value)
            i += 1

    execute(input_data.split())
    return stack
