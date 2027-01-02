
class Calculator:
    def __init__(self):
        self.operators={'+':lambda x,y:x+y,'-':lambda x,y:x-y,'*':lambda x,y:x*y,'/':lambda x,y:x/y,'^':lambda x,y:x**y}
    def calculate(self, expression):
        try:
            # tokenize numbers and operators
            tokens=[]; i=0
            while i<len(expression):
                if expression[i].isdigit() or expression[i]=='.':
                    j=i
                    while j<len(expression) and (expression[j].isdigit() or expression[j]=='.'): j+=1
                    tokens.append(float(expression[i:j])); i=j
                elif expression[i] in self.operators: tokens.append(expression[i]); i+=1
                elif expression[i].isspace(): i+=1
                else: return None
            operand_stack=[]; operator_stack=[]
            for tok in tokens:
                if isinstance(tok,float): operand_stack.append(tok)
                else:
                    while operator_stack and self.precedence(operator_stack[-1])>=self.precedence(tok):
                        operand_stack, operator_stack=self.apply_operator(operand_stack, operator_stack)
                    operator_stack.append(tok)
            while operator_stack:
                operand_stack, operator_stack=self.apply_operator(operand_stack, operator_stack)
            return operand_stack[0] if operand_stack else None
        except Exception: return None
    def precedence(self, operator):
        return {'+':1,'-':1,'*':2,'/':2,'^':3}.get(operator,0)
    def apply_operator(self, operand_stack, operator_stack):
        if not operator_stack or len(operand_stack)<2: return operand_stack, operator_stack
        op=operator_stack.pop(); y=operand_stack.pop(); x=operand_stack.pop()
        operand_stack.append(self.operators[op](x,y))
        return operand_stack, operator_stack
