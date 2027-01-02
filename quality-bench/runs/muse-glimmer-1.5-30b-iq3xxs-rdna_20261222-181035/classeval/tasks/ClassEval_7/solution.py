
class BalancedBrackets:
    def __init__(self, expr):
        self.stack=[]; self.left_brackets=['(','{','[']; self.right_brackets=[')', '}', ']']; self.expr=expr
    def clear_expr(self): self.expr=''; self.stack=[]
    def check_balanced_brackets(self):
        pairs={')':'(',']':'[','}':'{'}
        stack=[]
        for ch in self.expr:
            if ch in self.left_brackets: stack.append(ch)
            elif ch in self.right_brackets:
                if not stack or stack[-1]!=pairs[ch]: return False
                stack.pop()
        return len(stack)==0
