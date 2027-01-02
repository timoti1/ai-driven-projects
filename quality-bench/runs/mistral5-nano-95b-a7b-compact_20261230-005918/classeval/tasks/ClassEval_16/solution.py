import re


class Calculator:
    """Evaluate arithmetic expressions with +, -, *, /, and ^."""

    def __init__(self):
        self.operators = {
            '+': lambda x, y: x + y,
            '-': lambda x, y: x - y,
            '*': lambda x, y: x * y,
            '/': lambda x, y: x / y,
            '^': lambda x, y: x ** y,
        }

    def calculate(self, expression):
        try:
            tokens = re.findall(r"\d+(?:\.\d+)?|[()+\-*/^]", expression)
            if not tokens or "".join(tokens) != re.sub(r"\s+", "", expression):
                return None
            # Recursive-descent parser, with right associative exponentiation.
            position = 0

            def parse_expression():
                nonlocal position
                value = parse_term()
                while position < len(tokens) and tokens[position] in ("+", "-"):
                    op = tokens[position]
                    position += 1
                    value = self.operators[op](value, parse_term())
                return value

            def parse_term():
                nonlocal position
                value = parse_power()
                while position < len(tokens) and tokens[position] in ("*", "/"):
                    op = tokens[position]
                    position += 1
                    value = self.operators[op](value, parse_power())
                return value

            def parse_power():
                nonlocal position
                value = parse_primary()
                if position < len(tokens) and tokens[position] == "^":
                    position += 1
                    value = self.operators["^"](value, parse_power())
                return value

            def parse_primary():
                nonlocal position
                if position >= len(tokens):
                    raise ValueError
                token = tokens[position]
                if token == "(":
                    position += 1
                    value = parse_expression()
                    if position >= len(tokens) or tokens[position] != ")":
                        raise ValueError
                    position += 1
                    return value
                if token in ("+", "-"):
                    position += 1
                    value = parse_primary()
                    return -value if token == "-" else value
                position += 1
                return float(token)

            result = parse_expression()
            if position != len(tokens):
                return None
            return result
        except (ValueError, TypeError, ZeroDivisionError, IndexError):
            return None

    def precedence(self, operator):
        return {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}.get(operator, 0)

    def apply_operator(self, operand_stack, operator_stack):
        if not operator_stack or len(operand_stack) < 2:
            return operand_stack, operator_stack
        operator = operator_stack.pop()
        right = operand_stack.pop()
        left = operand_stack.pop()
        operand_stack.append(self.operators[operator](left, right))
        return operand_stack, operator_stack
