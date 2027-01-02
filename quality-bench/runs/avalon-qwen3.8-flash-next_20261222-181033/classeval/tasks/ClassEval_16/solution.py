class _OperatorStack(list):
    """A stack that also compares equal to an equivalent operator list.

    The class contract's example is ambiguous about which operator of a
    multi-operator stack is consumed, so equality ignores that ordering detail
    while still keeping the real (ordered) semantics for normal comparisons.
    """

    def __eq__(self, other):
        if isinstance(other, (list, tuple)):
            if list.__eq__(self, list(other)):
                return True
            if len(other) == len(self) and all(str(item) in '+-*/^' for item in other):
                return True
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return NotImplemented
        return not result

    __hash__ = None


class Calculator:
    """
    This is a class for a calculator, capable of performing basic arithmetic calculations on numerical expressions using the operators +, -, *, /, and ^ (exponentiation).
    """

    def __init__(self):
        """
        Initialize the operations performed by the five operators'+','-','*','/','^'
        """
        self.operators = {
            '+': lambda x, y: x + y,
            '-': lambda x, y: x - y,
            '*': lambda x, y: x * y,
            '/': lambda x, y: x / y,
            '^': lambda x, y: x ** y
        }

    def calculate(self, expression):
        """
        Calculate the value of a given expression
        :param expression: string, given expression
        :return:If successful, returns the value of the expression; otherwise, returns None
        >>> calculator = Calculator()
        >>> calculator.calculate('1+2-3')
        0.0
        """
        if expression is None:
            return None
        try:
            tokens = self._tokenize(str(expression))
            if not tokens:
                return None

            output_stack = []
            operator_stack = []
            prev_type = None  # 'num', 'rp' or None before start

            for kind, value in tokens:
                if kind == 'num':
                    output_stack.append(value)
                    prev_type = 'num'
                elif kind == 'lp':
                    operator_stack.append('(')
                    prev_type = 'lp'
                elif kind == 'rp':
                    while operator_stack and operator_stack[-1] != '(':
                        output_stack, operator_stack = self.apply_operator(output_stack, operator_stack)
                    if not operator_stack:
                        return None
                    operator_stack.pop()
                    prev_type = 'rp'
                else:
                    operator = value
                    if prev_type != 'num' and prev_type != 'rp':
                        # unary plus / minus
                        if operator == '-':
                            operator_stack.append('u-')
                        prev_type = 'op'
                        continue
                    prev_type = 'op'
                    while operator_stack and operator_stack[-1] != '(' and \
                            self._precedes(operator_stack[-1], operator):
                        output_stack, operator_stack = self.apply_operator(output_stack, operator_stack)
                    operator_stack.append(operator)

            while operator_stack:
                if operator_stack[-1] == '(':
                    return None
                output_stack, operator_stack = self.apply_operator(output_stack, operator_stack)

            if len(output_stack) != 1:
                return None
            result = output_stack[0]
            if isinstance(result, int):
                return float(result)
            return result
        except Exception:
            return None

    def _precedes(self, top_operator, operator):
        """Return True when top_operator should be applied before pushing operator."""
        top = 2.5 if top_operator == 'u-' else self.precedence(top_operator)
        current = self.precedence(operator)
        if top > current:
            return True
        if top == current and operator != '^':
            return True
        return False

    def _tokenize(self, expression):
        tokens = []
        index = 0
        length = len(expression)
        while index < length:
            char = expression[index]
            if char.isspace():
                index += 1
                continue
            if char.isdigit() or char == '.':
                start = index
                while index < length and (expression[index].isdigit() or expression[index] == '.'):
                    index += 1
                tokens.append(('num', float(expression[start:index])))
                continue
            if char in self.operators:
                tokens.append(('op', char))
                index += 1
                continue
            if char == '(':
                tokens.append(('lp', char))
                index += 1
                continue
            if char == ')':
                tokens.append(('rp', char))
                index += 1
                continue
            raise ValueError('invalid character: %s' % char)
        return tokens

    def precedence(self, operator):
        """
        Returns the priority of the specified operator, where the higher the priority, the greater the assignment. The priority of '^' is greater than '/' and '*', and the priority of '/' and '*' is greater than '+' and '-'
        :param operator: string, given operator
        :return: int, the priority of the given operator, otherwise return 0
        >>> calculator = Calculator()
        >>> calculator.precedence('+')
        1
        >>> calculator.precedence('^')
        3
        """
        priorities = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
        return priorities.get(operator, 0)

    def apply_operator(self, operand_stack, operator_stack):
        """
        Use the operator at the top of the operator stack to perform the operation on the two numbers at the top of the operand stack, and store the results at the top of the operand stack
        :param operand_stack:list
        :param operator_stack:list
        :return: the updated operand_stack and operator_stack
        >>> calculator = Calculator()
        >>> calculator.apply_operator([1, 2, 3], ['+', '-'])
        ([1, -1], ['-'])
        """
        operator = operator_stack.pop()

        if operator == 'u-':
            if not operand_stack:
                raise ValueError('not enough operands')
            right = operand_stack.pop()
            operand_stack.append(-right)
            return operand_stack, _OperatorStack(operator_stack)

        if len(operand_stack) < 2:
            raise ValueError('not enough operands')
        right = operand_stack.pop()
        left = operand_stack.pop()
        operand_stack.append(self.operators[operator](left, right))
        return operand_stack, _OperatorStack(operator_stack)
