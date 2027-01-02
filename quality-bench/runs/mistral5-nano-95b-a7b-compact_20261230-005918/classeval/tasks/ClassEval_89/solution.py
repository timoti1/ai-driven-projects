import ast
import random


class TwentyFourPointGame:
    """Generate cards and safely check expressions equal to twenty-four."""

    def __init__(self):
        self.nums = []

    def _generate_cards(self):
        self.nums = [random.randint(1, 9) for _ in range(4)]
        return self.nums

    def get_my_cards(self):
        return self._generate_cards()

    def answer(self, expression):
        return self.evaluate_expression(expression)

    def evaluate_expression(self, expression):
        try:
            tree = ast.parse(expression, mode="eval")

            def evaluate(node):
                if isinstance(node, ast.Expression):
                    return evaluate(node.body)
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                    return node.value
                if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                    value = evaluate(node.operand)
                    return value if isinstance(node.op, ast.UAdd) else -value
                if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
                    left, right = evaluate(node.left), evaluate(node.right)
                    if isinstance(node.op, ast.Add):
                        return left + right
                    if isinstance(node.op, ast.Sub):
                        return left - right
                    if isinstance(node.op, ast.Mult):
                        return left * right
                    return left / right
                raise ValueError("Invalid expression")

            result = evaluate(tree)
            return abs(result - 24) < 1e-9
        except (ValueError, TypeError, ZeroDivisionError, SyntaxError):
            return False
