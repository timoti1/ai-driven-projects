class Calculator:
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
            tokens = expression.replace(' ', '')
            operand_stack = []
            operator_stack = []
            number = ''
            i = 0
            while i < len(tokens):
                char = tokens[i]
                if char.isdigit() or char == '.':
                    number += char
                elif char in self.operators:
                    if number:
                        operand_stack.append(float(number))
                        number = ''
                    while (
                        operator_stack
                        and self.precedence(operator_stack[-1]) >= self.precedence(char)
                        and char != '^'
                    ):
                        operator = operator_stack.pop()
                        right = operand_stack.pop()
                        left = operand_stack.pop()
                        operand_stack.append(self.operators[operator](left, right))
                    operator_stack.append(char)
                elif char == '(':
                    operator_stack.append(char)
                elif char == ')':
                    while operator_stack and operator_stack[-1] != '(':
                        operator = operator_stack.pop()
                        right = operand_stack.pop()
                        left = operand_stack.pop()
                        operand_stack.append(self.operators[operator](left, right))
                    if operator_stack:
                        operator_stack.pop()
                else:
                    return None
                i += 1
            if number:
                operand_stack.append(float(number))
            while operator_stack:
                operator = operator_stack.pop()
                if operator == '(':
                    return None
                right = operand_stack.pop()
                left = operand_stack.pop()
                operand_stack.append(self.operators[operator](left, right))
            return float(operand_stack[0]) if len(operand_stack) == 1 else None
        except (ValueError, TypeError, IndexError, ZeroDivisionError, OverflowError):
            return None

    def precedence(self, operator):
        return {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}.get(operator, 0)

    def apply_operator(self, operand_stack, operator_stack):
        if not operand_stack or not operator_stack:
            return operand_stack, operator_stack
        operator = operator_stack.pop()
        right = operand_stack.pop()
        left = operand_stack.pop()
        operand_stack.append(self.operators[operator](left, right))
        return operand_stack, operator_stack
