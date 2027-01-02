def answer(question):
    q=question.replace("?","").split()
    if not q or q[0]!="What": raise ValueError("question")
    # find number
    import re
    nums=[]
    ops=[]
    for tok in q[1:]:
        if tok.isdigit() or (tok[0]=='-' and tok[1:].isdigit()): nums.append(int(tok))
        elif tok in ("plus","minus","multiplied","divided","to","the","power","square","cube","square","root"):
            ops.append(tok)
    if not nums: raise ValueError("no number")
    result=nums[0]
    # parse sequentially
    i=1
    # token scan
    tokens=q[1:]
    idx=0; first=True
    # simpler state machine
    expect_num=True
    for tok in tokens:
        if tok.isdigit() or (tok.startswith("-") and tok[1:].isdigit()):
            if first: result=int(tok); first=False
            elif op=="plus": result+=int(tok)
            elif op=="minus": result-=int(tok)
            elif op=="multiplied": result*=int(tok)
            elif op=="divided": result//=int(tok) if result>=0 else -(-result//int(tok))  # trunc?
            elif op=="power": result=result**int(tok)
        elif tok in ("plus","minus","multiplied","divided","power"):
            op=tok
        elif tok=="square": result=result**2
        elif tok=="cube": result=result**3
        elif tok=="root": result=int(result**0.5)
    return result
