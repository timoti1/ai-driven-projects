from collections import deque
from decimal import Decimal
import re


class ExpressionCalculator:
    def __init__(self):
        self.postfix_stack = deque()
        self.operat_priority = [0, 3, 2, 1, -1, 1, 0, 2]

    def calculate(self, expression):
        self.prepare(expression)
        values = []
        for token in self.postfix_stack:
            if self.is_operator(token) and token not in ('(', ')'):
                second = values.pop()
                first = values.pop()
                values.append(self._calculate(first, second, token))
            else:
                values.append(Decimal(token))
        return float(values[0])

    def prepare(self, expression):
        tokens = re.findall(r'\d+(?:\.\d+)?|[()+\-*/%]', expression)
        output = []
        operators = []
        priority = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '(': 0, ')': 0}
        for token in tokens:
            if token not in ('+', '-', '*', '/', '%', '(', ')'):
                output.append(token)
            elif token == '(':
                operators.append(token)
            elif token == ')':
                while operators and operators[-1] != '(':
                    output.append(operators.pop())
                if operators:
                    operators.pop()
            else:
                while operators and operators[-1] != '(' and priority[operators[-1]] >= priority[token]:
                    output.append(operators.pop())
                operators.append(token)
        while operators:
            output.append(operators.pop())
        self.postfix_stack = output
        return output

    @staticmethod
    def is_operator(c):
        return c in {'+', '-', '*', '/', '(', ')', '%'}

    def compare(self, cur, peek):
        priority = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '(': 0, ')': 0}
        return priority.get(cur, 0) >= priority.get(peek, 0)

    @staticmethod
    def _calculate(first_value, second_value, current_op):
        first = Decimal(str(first_value))
        second = Decimal(str(second_value))
        if current_op == '+':
            return first + second
        if current_op == '-':
            return first - second
        if current_op == '*':
            return first * second
        if current_op == '/':
            return first / second
        if current_op == '%':
            return first % second
        raise ValueError('Unknown operator')

    @staticmethod
    def transform(expression):
        return ''.join(expression.split())
