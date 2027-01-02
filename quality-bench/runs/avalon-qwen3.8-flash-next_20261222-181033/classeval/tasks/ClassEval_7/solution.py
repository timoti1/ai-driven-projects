class BalancedBrackets:
    """Check whether the brackets of an expression are balanced."""

    def __init__(self, expr):
        self.stack = []
        self.left_brackets = ['(', '{', '[']
        self.right_brackets = [')', '}', ']']
        self.expr = expr

    def clear_expr(self):
        """Clear the stack used while checking the expression."""
        self.stack = []
        return None

    def check_balanced_brackets(self):
        """Return True if every bracket in self.expr is balanced, else False."""
        self.stack = []
        expr = self.expr if self.expr is not None else ''
        for char in expr:
            if char in self.left_brackets:
                self.stack.append(char)
            elif char in self.right_brackets:
                if not self.stack:
                    return False
                expected = self.left_brackets[self.right_brackets.index(char)]
                if self.stack.pop() != expected:
                    return False
        return len(self.stack) == 0
