class StackUnderflowError(Exception): pass
def evaluate(input_data):
    stack=[]; defs={}
    tokens=[]
    for line in input_data:
        tokens.extend(line.split())
    i=0
    while i<len(tokens):
        tok=tokens[i]
        if tok.upper()==":":
            # define until ;
            name=None; body=[]
            i+=1
            while i<len(tokens) and tokens[i]!=";":
                if name is None: name=tokens[i].upper()
                else: body.append(tokens[i].upper())
                i+=1
            defs[name]=body
        elif tok.upper() in defs:
            # expand
            tokens[i:i+1]=defs[tok.upper()]
        elif tok.upper()=="DUP":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(stack[-1])
        elif tok.upper()=="DROP":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.pop()
        elif tok.upper()=="SWAP":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack[-1],stack[-2]=stack[-2],stack[-1]
        elif tok.upper()=="OVER":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack[-2])
        elif tok.upper()=="ROT":
            if len(stack)<3: raise StackUnderflowError("stack underflow")
            stack[-3],stack[-2],stack[-1]=stack[-2],stack[-1],stack[-3]
        elif tok.upper()=="+":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop()+stack.pop())
        elif tok.upper()=="-":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop(); stack.append(stack.pop()-b)
        elif tok.upper()=="*":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop()*stack.pop())
        elif tok.upper()=="/":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop()
            if b==0: raise ValueError("division by zero")
            stack.append(int(stack.pop()/b))  # trunc toward zero
        elif tok.upper()=="MOD":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop(); stack.append(stack.pop()%b)
        elif tok.upper()=="MAX":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(max(stack.pop(),stack.pop()))
        elif tok.upper()=="MIN":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(min(stack.pop(),stack.pop()))
        elif tok.upper()=="^":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop(); stack.append(stack.pop()**b)
        elif tok.upper()=="&":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop() & stack.pop())
        elif tok.upper()=="|":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop() | stack.pop())
        elif tok.upper()=="XOR":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop() ^ stack.pop())
        elif tok.upper()==">":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop(); stack.append(1 if stack.pop()>b else 0)
        elif tok.upper()=="<":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            b=stack.pop(); stack.append(1 if stack.pop()<b else 0)
        elif tok.upper()=="=":
            if len(stack)<2: raise StackUnderflowError("stack underflow")
            stack.append(1 if stack.pop()==stack.pop() else 0)
        elif tok.upper()=="0<":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(1 if stack.pop()<0 else 0)
        elif tok.upper()=="0=":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(1 if stack.pop()==0 else 0)
        elif tok.upper()=="0>":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(1 if stack.pop()>0 else 0)
        elif tok.upper()=="1+":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop()+1)
        elif tok.upper()=="1-":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop()-1)
        elif tok.upper()=="2*":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(stack.pop()*2)
        elif tok.upper()=="2/":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(int(stack.pop()/2))
        elif tok.upper()=="NEGATE":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(-stack.pop())
        elif tok.upper()=="ABS":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(abs(stack.pop()))
        elif tok.upper()=="NOT":
            if len(stack)<1: raise StackUnderflowError("stack underflow")
            stack.append(0 if stack.pop()!=0 else 1)
        elif tok.upper()=="^" or tok.upper()=="AND":
            pass
        else:
            try:
                stack.append(int(tok))
            except:
                raise ValueError(f"invalid token {tok}")
        i+=1
    return stack
