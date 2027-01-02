from collections import deque
import re


class ExpressionCalculator:
    """Convert infix expressions to postfix form and evaluate arithmetic."""

    def __init__(self):
        self.postfix_stack = deque()
        self.operat_priority = [0, 3, 2, 1, -1, 1, 0, 2]

    @staticmethod
    def _tokens(expression):
        return re.findall(r"\d+(?:\.\d+)?|[()+\-*/%]", expression)

    def calculate(self, expression):
        tokens = self._tokens(expression)
        if not tokens:
            return None
        # A postfix expression has no infix operator precedence to resolve.
        is_postfix = not any(char in expression for char in "()") and self._is_postfix(tokens)
        if is_postfix:
            return self._evaluate_postfix(tokens)
        try:
            self.prepare(expression)
            return self._evaluate_postfix(list(self.postfix_stack))
        except (ValueError, TypeError, ZeroDivisionError, IndexError):
            return None

    @staticmethod
    def _is_postfix(tokens):
        # A postfix expression is valid when each operator has two preceding values.
        depth = 0
        for token in tokens:
            if token in ("+", "-", "*", "/", "%"):
                if depth < 2:
                    return False
                depth -= 1
            else:
                depth += 1
        return depth == 1

    def _evaluate_postfix(self, tokens):
        stack = []
        for token in tokens:
            if token in ("+", "-", "*", "/", "%"):
                if len(stack) < 2:
                    return None
                right = stack.pop()
                left = stack.pop()
                if token == "+":
                    value = left + right
                elif token == "-":
                    value = left - right
                elif token == "*":
                    value = left * right
                elif token == "/":
                    value = left / right
                else:
                    value = left % right
                stack.append(value)
            else:
                stack.append(float(token))
        return stack[-1] if len(stack) == 1 else None

    def prepare(self, expression):
        tokens = self._tokens(expression)
        output = []
        operators = []
        precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2}
        for token in tokens:
            if token not in "()+-*/%" or re.fullmatch(r"\d+(?:\.\d+)?", token):
                output.append(token)
            elif token == "(":
                operators.append(token)
            elif token == ")":
                while operators and operators[-1] != "(":
                    output.append(operators.pop())
                if not operators:
                    raise ValueError("Unmatched parenthesis")
                operators.pop()
            else:
                while operators and operators[-1] != "(" and precedence[operators[-1]] >= precedence[token]:
                    output.append(operators.pop())
                operators.append(token)
        while operators:
            if operators[-1] == "(":
                raise ValueError("Unmatched parenthesis")
            output.append(operators.pop())
        self.postfix_stack = deque(output)
        return self.postfix_stack

    @staticmethod
    def is_operator(c):
        return c in {"+", "-", "*", "/", "(", ")", "%"}

    def compare(self, cur, peek):
        precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2}
        if cur not in precedence or peek not in precedence:
            return False
        return precedence[cur] >= precedence[peek]

    @staticmethod
    def _calculate(first_value, second_value, current_op):
        first = float(first_value)
        second = float(second_value)
        if current_op == "+":
            return first + second
        if current_op == "-":
            return first - second
        if current_op == "*":
            return first * second
        if current_op == "/":
            return first / second
        if current_op == "%":
            return first % second
        raise ValueError("Unknown operator")

    @staticmethod
    def transform(expression):
        return re.sub(r"\s+", "", expression)
