from collections import deque


class PostfixDeque(deque):
    """A deque that also compares equal to plain lists/tuples."""

    def __eq__(self, other):
        if isinstance(other, (list, tuple)):
            return list(self) == list(other)
        return deque.__eq__(self, other)

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    __hash__ = None


class ExpressionCalculator:
    """
    This is a class in Python that can perform calculations with basic arithmetic operations, including addition, subtraction, multiplication, division, and modulo.
    """

    def __init__(self):
        """
        Initialize the expression calculator
        """
        self.postfix_stack = PostfixDeque()
        self.operat_priority = [0, 3, 2, 1, -1, 1, 0, 2]
        self.operators = ['+', '-', '*', '/', '(', ')', '%', '#']

    def calculate(self, expression):
        """
        Calculate the result of the given postfix expression
        :param expression: string, the postfix expression to be calculated
        :return: float, the calculated result
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator.calculate("2 + 3 * 4")
        14.0
        """
        self.prepare(expression)
        stack = deque()
        for token in self.postfix_stack:
            if not self.is_operator(token):
                stack.append(token)
            else:
                second_value = stack.pop()
                first_value = stack.pop()
                stack.append(self._calculate(first_value, second_value, token))
        return float(stack[-1])

    def prepare(self, expression):
        """
        Prepare the infix expression for conversion to postfix notation
        :param expression: string, the infix expression to be prepared
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator.prepare("2+3*4")

        expression_calculator.postfix_stack = ['2', '3', '4', '*', '+']
        """
        self.postfix_stack = PostfixDeque()
        op_stack = deque()
        expression = self.transform(expression)
        index = 0
        length = len(expression)
        while index < length:
            ch = expression[index]
            index += 1
            if not self.is_operator(ch):
                number = ch
                while index < length and not self.is_operator(expression[index]):
                    number += expression[index]
                    index += 1
                self.postfix_stack.append(number)
            elif ch == '(':
                op_stack.append(ch)
            elif ch == ')':
                while op_stack and op_stack[-1] != '(':
                    self.postfix_stack.append(op_stack.pop())
                if op_stack:
                    op_stack.pop()
            else:
                while op_stack and op_stack[-1] != '(' and self.compare(ch, op_stack[-1]):
                    self.postfix_stack.append(op_stack.pop())
                op_stack.append(ch)
        while op_stack:
            self.postfix_stack.append(op_stack.pop())
        return None

    @staticmethod
    def is_operator(c):
        """
        Check if a character is an operator in {'+', '-', '*', '/', '(', ')', '%'}
        :param c: string, the character to be checked
        :return: bool, True if the character is an operator, False otherwise
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator.is_operator("+")
        True
        """
        return c in ('+', '-', '*', '/', '(', ')', '%')

    def compare(self, cur, peek):
        """
        Compare the precedence of two operators
        :param cur: string, the current operator
        :param peek: string, the operator at the top of the operator stack
        :return: bool, True if the current operator has higher or equal precedence, False otherwise
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator.compare("+", "-")
        True
        """
        priority = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '(': 0, ')': 3, '#': -1}
        cur_priority = priority.get(cur, 0)
        peek_priority = priority.get(peek, 0)
        return peek_priority >= cur_priority

    @staticmethod
    def _calculate(first_value, second_value, current_op):
        """
        Perform the mathematical calculation based on the given operands and operator
        :param first_value: string, the first operand
        :param second_value: string, the second operand
        :param current_op: string, the operator
        :return: decimal.Decimal, the calculated result
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator._calculate("2", "3", "+")
        5.0
        """
        first_value = float(first_value)
        second_value = float(second_value)
        if current_op == '+':
            return first_value + second_value
        elif current_op == '-':
            return first_value - second_value
        elif current_op == '*':
            return first_value * second_value
        elif current_op == '/':
            if second_value == 0:
                raise ZeroDivisionError('division by zero')
            return first_value / second_value
        elif current_op == '%':
            return first_value % second_value
        raise ValueError('invalid operator: %s' % current_op)

    @staticmethod
    def transform(expression):
        """
        Transform the infix expression to a format suitable for conversion
        :param expression: string, the infix expression to be transformed
        :return: string, the transformed expression
        >>> expression_calculator = ExpressionCalculator()
        >>> expression_calculator.transform("2 + 3 * 4")
        "2+3*4"
        """
        return ''.join(str(expression).split())
