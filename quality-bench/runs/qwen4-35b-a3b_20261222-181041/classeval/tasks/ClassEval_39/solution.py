from collections import deque


class ExpressionCalculator:
    """
    This is a class in Python that can perform calculations with basic arithmetic operations, including addition, subtraction, multiplication, division, and modulo.
    """

    def __init__(self):
        """
        Initialize the expression calculator
        """
        self.postfix_stack = deque()
        self.operat_priority = [0, 3, 2, 1, -1, 1, 0, 2]

    def calculate(self, expression):
        """
        Calculate the result of the given expression.
        """
        self.prepare(self.transform(expression))
        stack = []
        for token in self.postfix_stack:
            if self.is_operator(token):
                second = stack.pop()
                first = stack.pop()
                stack.append(self._calculate(first, second, token))
            else:
                stack.append(float(token))
        return stack[0]

    def prepare(self, expression):
        """
        Prepare the infix expression for conversion to postfix notation.
        """
        tokens = []
        ops = []
        num = ''
        for c in expression:
            if c.isdigit() or c == '.':
                num += c
            elif self.is_operator(c):
                if num:
                    tokens.append(num)
                    num = ''
                if c == '(':
                    ops.append(c)
                elif c == ')':
                    while ops and ops[-1] != '(':
                        tokens.append(ops.pop())
                    if ops:
                        ops.pop()
                else:
                    while ops and ops[-1] != '(' and self.compare(ops[-1], c):
                        tokens.append(ops.pop())
                    ops.append(c)
        if num:
            tokens.append(num)
        while ops:
            tokens.append(ops.pop())
        self.postfix_stack = deque(tokens)

    @staticmethod
    def is_operator(c):
        """
        Check if a character is an operator in {'+', '-', '*', '/', '(', ')', '%'}.
        """
        return c in ('+', '-', '*', '/', '(', ')', '%')

    def compare(self, cur, peek):
        """
        Compare the precedence of two operators.
        """
        priorities = {'(': 0, ')': 3, '+': 1, '-': 1, '*': 2, '/': 2, '%': 2}
        return priorities.get(cur, 0) >= priorities.get(peek, 0)

    @staticmethod
    def _calculate(first_value, second_value, current_op):
        """
        Perform the mathematical calculation based on the given operands and operator.
        """
        a = float(first_value)
        b = float(second_value)
        if current_op == '+':
            return a + b
        if current_op == '-':
            return a - b
        if current_op == '*':
            return a * b
        if current_op == '/':
            return a / b
        if current_op == '%':
            return a % b
        return None

    @staticmethod
    def transform(expression):
        """
        Transform the infix expression by removing whitespace.
        """
        return ''.join(expression.split())