import random
import ast
import operator


class TwentyFourPointGame:
    def __init__(self) -> None:
        self.nums = []

    def _generate_cards(self):
        self.nums = [random.randint(1, 9) for _ in range(4)]
        return self.nums

    def get_my_cards(self):
        return self._generate_cards()

    def answer(self, expression):
        return self.evaluate_expression(expression)

    def evaluate_expression(self, expression):
        operations = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
        }
        try:
            tree = ast.parse(expression, mode='eval')
            used = []

            def evaluate(node):
                if isinstance(node, ast.Expression):
                    return evaluate(node.body)
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                    used.append(node.value)
                    return node.value
                if isinstance(node, ast.BinOp) and type(node.op) in operations:
                    return operations[type(node.op)](evaluate(node.left), evaluate(node.right))
                if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                    value = evaluate(node.operand)
                    return value if isinstance(node.op, ast.UAdd) else -value
                raise ValueError('Invalid expression')

            result = evaluate(tree)
            remaining = self.nums.copy()
            for value in used:
                if value not in remaining:
                    return False
                remaining.remove(value)
            return abs(result - 24) < 1e-9
        except (ValueError, SyntaxError, TypeError, ZeroDivisionError, OverflowError):
            return False
