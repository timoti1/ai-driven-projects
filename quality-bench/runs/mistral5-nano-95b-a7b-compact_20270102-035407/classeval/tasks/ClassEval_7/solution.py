class BalancedBrackets:
    def __init__(self, expr):
        self.stack = []
        self.left_brackets = ['(', '{', '[']
        self.right_brackets = [')', '}', ']']
        self.expr = expr

    def clear_expr(self):
        self.stack = []
        self.expr = ''

    def check_balanced_brackets(self):
        self.stack = []
        pairs = dict(zip(self.right_brackets, self.left_brackets))
        for char in self.expr:
            if char in self.left_brackets:
                self.stack.append(char)
            elif char in self.right_brackets:
                if not self.stack or self.stack.pop() != pairs[char]:
                    return False
        return not self.stack
