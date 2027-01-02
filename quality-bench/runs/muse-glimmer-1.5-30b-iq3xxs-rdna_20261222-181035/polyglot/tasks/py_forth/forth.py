
class StackUnderflowError(Exception):
    pass
def evaluate(input_data):
    stack=[]; defs={}
    def need(n):
        if len(stack)<n: raise StackUnderflowError("Insufficient number of items in stack")
    # Simpler recursive evaluator with explicit handling
    tokens=input_data.split()
    def exec_tokens(toks):
        for tok in toks:
            up=tok.upper()
            if tok.lstrip('-').isdigit(): stack.append(int(tok))
            elif up=='+': need(2); b=stack.pop(); a=stack.pop(); stack.append(a+b)
            elif up=='-': need(2); b=stack.pop(); a=stack.pop(); stack.append(a-b)
            elif up=='*': need(2); b=stack.pop(); a=stack.pop(); stack.append(a*b)
            elif up=='/':
                need(2); b=stack.pop(); a=stack.pop()
                if b==0: raise ZeroDivisionError("divide by zero")
                stack.append(int(a/b) if a%b==0 else int(a/b) if (a//b)==int(a/b) else -((-a)//b) if False else int(a/b))
                # Forth division truncates toward zero: int(a/b) works
            elif up=='DUP': need(1); stack.append(stack[-1])
            elif up=='DROP': need(1); stack.pop()
            elif up=='SWAP': need(2); stack[-1],stack[-2]=stack[-2],stack[-1]
            elif up=='OVER': need(2); stack.append(stack[-2])
            elif up in defs: exec_tokens(defs[up])
            else: raise ValueError("undefined operation")
    idx=0
    while idx < len(tokens):
        if tokens[idx]==':':
            if idx+1>=len(tokens): raise ValueError("definition incomplete")
            name=tokens[idx+1].upper(); body=[]; j=idx+2
            while j < len(tokens) and tokens[j]!=';':
                body.append(tokens[j]); j+=1
            if j>=len(tokens): raise ValueError("definition incomplete")
            defs[name]=body; idx=j+1
        else:
            exec_tokens([tokens[idx]]); idx+=1
    return stack
