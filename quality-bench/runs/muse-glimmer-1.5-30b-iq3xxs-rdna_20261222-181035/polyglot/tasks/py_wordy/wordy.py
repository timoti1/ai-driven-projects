
def answer(question):
    import re
    q=question.lower().replace('?','').replace('plus','+').replace('minus','-').replace('multiplied by','*').replace('times','*').replace('divided by','/')
    # parse numbers and ops
    tokens=re.findall(r'-?\d+|[+\-*/]', q)
    # tokens include signs; evaluate left to right with python precedence? Wordy uses + - * / only, evaluate sequentially? Use eval on cleaned expression
    expr=''.join(tokens)
    # handle "what is" etc removed
    return eval(expr)
