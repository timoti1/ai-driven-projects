class Calculator:
    def __init__(self):
        self.operators={'+':lambda x,y:x+y,'-':lambda x,y:x-y,'*':lambda x,y:x*y,'/':lambda x,y:x/y,'^':lambda x,y:x**y}
    def precedence(self, operator): return {'+':1,'-':1,'*':2,'/':2,'^':3}.get(operator,0)
    def apply_operator(self, operand_stack, operator_stack):
        op=operator_stack.pop(); b=operand_stack.pop(); a=operand_stack.pop()
        operand_stack.append(self.operators[op](a,b)); return operand_stack, operator_stack
    def calculate(self, expression):
        try:
            ops=[]; vals=[]
            i=0
            while i < len(expression):
                c=expression[i]
                if c.isdigit() or c=='.':
                    j=i
                    while j<len(expression) and (expression[j].isdigit() or expression[j]=='.'): j+=1
                    vals.append(float(expression[i:j])); i=j
                elif c in self.operators:
                    while ops and self.precedence(ops[-1])>=self.precedence(c): self.apply_operator(vals, ops)
                    ops.append(c); i+=1
                elif c=='(':
                    ops.append(c); i+=1
                elif c==')':
                    while ops and ops[-1]!='(': self.apply_operator(vals, ops)
                    if ops: ops.pop()
                    i+=1
                else: i+=1
            while ops:
                if ops[-1]=='(': ops.pop()
                else: self.apply_operator(vals, ops)
            return vals[0] if len(vals)==1 else None
        except Exception: return None
