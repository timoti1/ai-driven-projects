class BalancedBrackets:

    def __init__(self, expr):
        self.stack = []
        self.left_brackets = ['(', '{', '[']
        self.right_brackets = [')', '}', ']']
        self.expr = expr

    def clear_expr(self):
        self.expr = ''
        self.stack = []

    def check_balanced_brackets(self):
        self.stack = []
        for char in self.expr:
            if char in self.left_brackets:
                self.stack.append(char)
            elif char in self.right_brackets:
                if not self.stack:
                    return False
                left = self.stack.pop()
                if self.left_brackets.index(left) != self.right_brackets.index(char):
                    return False
        return len(self.stack) == 0
