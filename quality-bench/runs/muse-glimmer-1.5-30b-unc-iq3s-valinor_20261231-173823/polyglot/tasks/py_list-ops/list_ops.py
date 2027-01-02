def append(l1,l2): return l1+l2
def concat(lists):
    out=[]
    for x in lists: out.extend(x)
    return out
def filter(function,list): return [x for x in list if function(x)]
def length(list):
    n=0
    for _ in list: n+=1
    return n
def map(function,list): return [function(x) for x in list]
def foldl(function,list,initial):
    acc=initial
    for x in list: acc=function(acc,x)
    return acc
def foldr(function,list,initial):
    acc=initial
    for x in reversed(list): acc=function(x,acc)
    return acc
def reverse(list): return list[::-1]
