
from collections import deque
from decimal import Decimal
class ExpressionCalculator:
    def __init__(self):
        self.postfix_stack=deque(); self.operat_priority=[0,3,2,1,-1,1,0,2]
    def calculate(self, expression):
        self.prepare(expression)
        stack=[]
        for tok in self.postfix_stack:
            if self.is_operator(tok):
                b=float(stack.pop()); a=float(stack.pop()); stack.append(self._calculate(str(a),str(b),tok))
            else: stack.append(tok)
        return float(stack[0]) if stack else None
    def prepare(self, expression):
        expr=self.transform(expression)
        # shunting-yard
        output=[]; ops=[]
        pri={'*':2,'/':2,'%':2,'+':1,'-':1,'(':0}
        for c in expr:
            if c.isdigit() or c=='.':
                # number token: accumulate handled below via parsing expr chars? Use regex tokenization instead
                pass
            # placeholder replaced below
        # tokenize
        import re
        tokens=re.findall(r'\d+\.?\d*|[-+*/%()]', expr)
        for tok in tokens:
            if tok.isdigit() or (tok.replace('.','',1).isdigit()): output.append(tok)
            elif tok=='(' : ops.append(tok)
            elif tok==')':
                while ops and ops[-1]!='(': output.append(ops.pop())
                if ops: ops.pop()
            else:
                while ops and ops[-1]!='(' and self.compare(ops[-1], tok): output.append(ops.pop())
                ops.append(tok)
        while ops: output.append(ops.pop())
        self.postfix_stack=deque(output)
    @staticmethod
    def is_operator(c): return c in '+-*/()%'
    def compare(self, cur, peek):
        pri={'*':2,'/':2,'%':2,'+':1,'-':1,'(':0}
        return pri.get(cur,0)>=pri.get(peek,0)
    @staticmethod
    def _calculate(first_value, second_value, current_op):
        a=Decimal(str(first_value)); b=Decimal(str(second_value))
        if current_op=='+': return float(a+b)
        if current_op=='-': return float(a-b)
        if current_op=='*': return float(a*b)
        if current_op=='/': return float(a/b)
        if current_op=='%': return float(a%b)
    @staticmethod
    def transform(expression): return expression.replace(' ','')
