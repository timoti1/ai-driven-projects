from collections import deque
from decimal import Decimal
class ExpressionCalculator:
    def __init__(self):
        self.postfix_stack=deque(); self.operat_priority=[0,3,2,1,-1,1,0,2]
    def calculate(self, expression):
        self.prepare(expression)
        stack=[]
        for tok in self.postfix_stack:
            if tok in '+-*/%()': 
                b=float(stack.pop()); a=float(stack.pop()); stack.append(self._calculate(str(a),str(b),tok))
            else: stack.append(tok)
        return float(stack[0]) if stack else None
    def prepare(self, expression):
        expr=self.transform(expression); self.postfix_stack=deque()
        ops=[]; prio={'+':1,'-':1,'*':2,'/':2,'%':2,'^':3}
        for ch in expr:
            if ch.isdigit() or ch=='.':
                # number (no spaces in transformed)
                pass
            # tokenise properly
        # redo tokenisation
        tokens=[]; i=0
        while i<len(expr):
            if expr[i].isdigit() or expr[i]=='.':
                j=i
                while j<len(expr) and (expr[j].isdigit() or expr[j]=='.'): j+=1
                tokens.append(expr[i:j]); i=j
            else: tokens.append(expr[i]); i+=1
        out=deque()
        for tok in tokens:
            if tok in '+-*/%^':
                while ops and ops[-1]!='(' and prio.get(ops[-1],0)>=prio.get(tok,0): out.append(ops.pop())
                ops.append(tok)
            elif tok=='(' : ops.append(tok)
            elif tok==')':
                while ops and ops[-1]!='(': out.append(ops.pop())
                if ops: ops.pop()
            else: out.append(tok)
        while ops: out.append(ops.pop())
        self.postfix_stack=out
    @staticmethod
    def is_operator(c): return c in '+-*/()%'
    def compare(self, cur, peek):
        prio={'+':1,'-':1,'*':2,'/':2,'%':2,'^':3,'(':0,')':0}
        return prio.get(cur,0)>=prio.get(peek,0)
    @staticmethod
    def _calculate(first_value, second_value, current_op):
        a=Decimal(str(first_value)); b=Decimal(str(second_value))
        if current_op=='+': return float(a+b)
        if current_op=='-': return float(a-b)
        if current_op=='*': return float(a*b)
        if current_op=='/': return float(a/b)
        if current_op=='%': return float(a%b)
        if current_op=='^': return float(a**b)
    @staticmethod
    def transform(expression): return ''.join(expression.split())
