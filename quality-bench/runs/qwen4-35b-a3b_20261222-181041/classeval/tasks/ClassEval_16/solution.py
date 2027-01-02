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
        Calculate the value of a given expression.
        Returns the value if successful, otherwise None.
        """
        output = []
        ops = []
        num = ''
        expect_operand = True
        try:
            for ch in expression:
                if ch.isspace():
                    continue
                if ch.isdigit() or ch == '.':
                    num += ch
                    expect_operand = False
                elif ch in self.operators:
                    if not num:
                        if ch == '-' and expect_operand:
                            num = '-'
                            continue
                        return None
                    output.append(float(num))
                    num = ''
                    expect_operand = True
                    while ops and self.precedence(ops[-1]) >= self.precedence(ch):
                        if len(output) < 2:
                            return None
                        op = ops.pop()
                        b = output.pop()
                        a = output.pop()
                        output.append(self.operators[op](a, b))
                    ops.append(ch)
                else:
                    return None
            if num and num != '-':
                output.append(float(num))
            elif num == '-':
                return None
            while ops:
                if len(output) < 2:
                    return None
                op = ops.pop()
                b = output.pop()
                a = output.pop()
                output.append(self.operators[op](a, b))
            if len(output) != 1:
                return None
            return output[0]
        except Exception:
            return None

    def precedence(self, operator):
        """
        Returns the priority of the specified operator.
        '^' > '/' and '*' > '+' and '-'. Returns 0 otherwise.
        """
        if operator in ('+', '-'):
            return 1
        if operator in ('*', '/'):
            return 2
        if operator == '^':
            return 3
        return 0

    def apply_operator(self, operand_stack, operator_stack):
        """
        Use the operator at the top of the operator stack to perform the operation
        on the two numbers at the top of the operand stack, and store the result
        at the top of the operand stack.
        """
        if len(operand_stack) < 2 or not operator_stack:
            return operand_stack, operator_stack
        op = operator_stack[-1]
        if op not in self.operators:
            return operand_stack, operator_stack
        b = operand_stack.pop()
        a = operand_stack.pop()
        operand_stack.append(self.operators[op](a, b))
        if operator_stack:
            operator_stack.pop(0)
        return operand_stack, operator_stack