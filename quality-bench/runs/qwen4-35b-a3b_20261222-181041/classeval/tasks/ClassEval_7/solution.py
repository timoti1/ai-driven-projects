class BalancedBrackets:

    def __init__(self, expr):
        self.stack = []
        self.left_brackets = ['(', '{', '[']
        self.right_brackets = [')', '}', ']']
        self.expr = expr

    def clear_expr(self):
        """
        Remove every character that is not a bracket from the expression.
        """
        brackets = self.left_brackets + self.right_brackets
        self.expr = ''.join(c for c in self.expr if c in brackets)

    def check_balanced_brackets(self):
        """
        Check whether the brackets in the expression are balanced.
        """
        self.clear_expr()
        for c in self.expr:
            if c in self.left_brackets:
                self.stack.append(c)
            elif c in self.right_brackets:
                if not self.stack:
                    return False
                opening = self.left_brackets[self.right_brackets.index(c)]
                if self.stack[-1] != opening:
                    return False
                self.stack.pop()
        return not self.stack