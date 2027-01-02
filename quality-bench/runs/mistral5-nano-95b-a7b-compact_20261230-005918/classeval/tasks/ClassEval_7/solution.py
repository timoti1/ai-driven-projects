class BalancedBrackets:
    def __init__(self, expr):
        self.stack = []
        self.left_brackets = ['(', '{', '[']
        self.right_brackets = [')', '}', ']']
        self.expr = expr

    def clear_expr(self):
        self.stack = []
        self.expr = ""

    def check_balanced_brackets(self):
        pairs = dict(zip(self.right_brackets, self.left_brackets))
        stack = []
        for char in self.expr:
            if char in self.left_brackets:
                stack.append(char)
            elif char in self.right_brackets:
                if not stack or stack.pop() != pairs[char]:
                    return False
        return not stack
