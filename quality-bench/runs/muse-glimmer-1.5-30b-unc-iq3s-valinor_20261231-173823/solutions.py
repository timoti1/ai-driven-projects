
from typing import List

def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word)-1, 0, -1):
        if word[i] in vowels and word[i-1] not in vowels and word[i+1] not in vowels:
            return word[i]
    return ""

def decode_cyclic(s):
    groups = [s[(3*i):min((3*i+3), len(s))] for i in range((len(s)+2)//3)]
    groups = [(group[-1]+group[:-1]) if len(group)==3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    result = operand[0]
    for op, val in zip(operator, operand[1:]):
        if op == '+': result += val
        elif op == '-': result -= val
        elif op == '*': result *= val
        elif op == '//': result //= val
        elif op == '**': result **= val
    return result

def match_parens(lst):
    def good(s):
        bal=0
        for ch in s:
            bal += 1 if ch=='(' else -1
            if bal<0: return False
        return bal==0
    return 'Yes' if good(lst[0]+lst[1]) or good(lst[1]+lst[0]) else 'No'

def sum_squares_133(lst):
    import math
    return sum(math.ceil(x)**2 for x in lst)

def numerical_letter_grade(grades):
    out=[]
    for g in grades:
        if g==4.0: out.append('A+')
        elif g>3.7: out.append('A')
        elif g>3.3: out.append('A-')
        elif g>3.0: out.append('B+')
        elif g>2.7: out.append('B')
        elif g>2.3: out.append('B-')
        elif g>2.0: out.append('C+')
        elif g>1.7: out.append('C')
        elif g>1.3: out.append('C-')
        elif g>1.0: out.append('D+')
        elif g>0.7: out.append('D')
        elif g>0.0: out.append('D-')
        else: out.append('E')
    return out

def select_words(s, n):
    if not s: return []
    vowels="aeiouAEIOU"
    res=[]
    for w in s.split():
        cons=sum(1 for ch in w if ch.isalpha() and ch not in vowels)
        if cons==n: res.append(w)
    return res

def minPath(grid, k):
    import functools
    n=len(grid)
    # BFS/DFS for lexicographically smallest path length k: greedy using DFS search for minimal sequence via recursion with memo? Use iterative deepening search picking smallest feasible next value that leads to completion (always possible except edges) - Actually any path length k exists, greedy smallest next neighbor value works because remaining steps always possible? Need ensure not dead? Grid >=2, any cell has neighbor, so always can extend. So greedy works.
    # Find smallest starting cell
    cells=sorted([(grid[i][j], i, j) for i in range(n) for j in range(n)])
    _, i, j = cells[0]
    path=[grid[i][j]]
    for _ in range(k-1):
        neigh=[]
        for di,dj in [(-1,0),(1,0),(0,-1),(0,1)]:
            ni,nj=i+di,j+dj
            if 0<=ni<n and 0<=nj<n: neigh.append((grid[ni][nj], ni, nj))
        neigh.sort()
        _, i, j = neigh[0]
        path.append(grid[i][j])
    return path

def hex_key(num):
    primes={'2','3','5','7','B','D'}
    return sum(1 for ch in num if ch in primes)

def is_sorted(lst):
    for i in range(len(lst)-1):
        if lst[i]>lst[i+1]: return False
    from collections import Counter
    return all(v<=2 for v in Counter(lst).values())

def double_the_difference(lst):
    return sum(x*x for x in lst if isinstance(x,int) and not isinstance(x,bool) and x>=0 and x%2==1)

def search(lst):
    from collections import Counter
    c=Counter(lst)
    cand=[k for k in c if k>0 and c[k]>=k]
    return max(cand) if cand else -1

def check_dict_case(d):
    if not d: return False
    if not all(isinstance(k,str) for k in d): return False
    return all(k.islower() for k in d) or all(k.isupper() for k in d)

def sum_squares(lst):
    # HumanEval/142 version (overrides 133 name; see note)
    total=0
    for i, x in enumerate(lst):
        if i%3==0: total+=x*x
        elif i%4==0: total+=x**3
        else: total+=x
    return total

def tri(n):
    # Compute sequence iteratively using definition? tri defined recursively odd depends on n+1. Compute increasing even then odd.
    # Values: tri(0?) Examples tri(3)=[1,3,2,8] so tri(0)=1, tri(1)=3
    res=[1]
    if n==0: return res
    res.append(3)  # tri1
    # for m>=2 compute in order: even directly, odd needs tri(m+1) which is even -> compute evens ahead
    # We'll compute up to n, using formula for even, and for odd tri(m)=tri(m-1)+tri(m-2)+tri(m+1)
    # Need tri(m+1) even known.
    vals={0:1,1:3}
    for m in range(2,n+1):
        if m%2==0: vals[m]=1+m/2
        else:
            # m+1 even
            vals[m]=vals[m-1]+vals[m-2]+(1+(m+1)/2)
    # Convert ints if integral
    out=[]
    for m in range(n+1):
        v=vals[m]
        if isinstance(v,float) and v.is_integer(): v=int(v)
        out.append(v)
    return out

def encrypt(s):
    out=""
    for ch in s:
        if 'a'<=ch<='z': out+=chr((ord(ch)-97+4)%26+97)
        elif 'A'<=ch<='Z': out+=chr((ord(ch)-65+4)%26+65)
        else: out+=ch
    return out

def is_nested(string):
    # Need subsequence with nested pair: exists i<j<k<l? Actually subsequence "[]"? Nested means a '[' ... '[' ... ']' ... ']' pattern as subsequence? Check known solution: scan, track depth, need max depth >=2 in a valid subsequence? Equivalent to exists '[' before ']' with another '[' before that ']' and ']' after... Simpler: greedily check if there exist indices a<b<c<d with s[a]='[', s[b]='[', s[c]=']', s[d]=']' ? For '[[]]' yes, '[][]' no (only two '[' but second pair... a=0,b=2,c=3,d=? none) , '[[][]]' yes, '[[]][[' yes (a0,b1,c2,d3). That matches examples.
    idx_open=[i for i,ch in enumerate(string) if ch=='[']
    idx_close=[i for i,ch in enumerate(string) if ch==']']
    if len(idx_open)<2 or len(idx_close)<2: return False
    # need two opens before two closes with opens before closes in order: first two opens and last two closes? Condition exists a<b, c<d, b<c
    for b in idx_open[1:]:
        for c in idx_close:
            if b<c and sum(1 for x in idx_open if x<b)>=1 and sum(1 for x in idx_close if x>c)>=1:
                return True
    return False

def file_name_check(file_name):
    if file_name.count('.')!=1: return 'No'
    name, ext = file_name.split('.')
    if ext not in ('txt','exe','dll'): return 'No'
    if not name or not name[0].isalpha(): return 'No'
    if sum(ch.isdigit() for ch in file_name)>3: return 'No'
    return 'Yes'

def simplify(x, n):
    def parse(f):
        a,b=f.split('/'); return int(a),int(b)
    x1,x2=parse(x); n1,n2=parse(n)
    return (x1*n1)%(x2*n2)==0

def get_row(lst, x):
    res=[]
    for r,row in enumerate(lst):
        cols=[c for c,val in enumerate(row) if val==x]
        cols.sort(reverse=True)
        res.extend((r,c) for c in cols)
    return res

def total_match(lst1, lst2):
    if sum(len(s) for s in lst1) <= sum(len(s) for s in lst2): return lst1
    return lst2

def is_simple_power(x, n):
    if x==1: return True  # n**0? Check examples: (1,4) true, (3,1) false. If n==1, only x==1 true
    if n<=1: return False
    p=1
    while p<x: p*=n
    return p==x

def bf(planet1, planet2):
    planets=["Mercury","Venus","Earth","Mars","Jupiter","Saturn","Uranus","Neptune"]
    if planet1 not in planets or planet2 not in planets: return ()
    a,b=planets.index(planet1), planets.index(planet2)
    if a>b: a,b=b,a
    return tuple(planets[a+1:b])

def odd_count(lst):
    out=[]
    for s in lst:
        n=sum(1 for ch in s if ch in '13579')
        out.append(f"the number of odd elements {n}n the str{n}ng {n} of the {n}nput.")
    return out

def compare(game, guess):
    return [abs(g-u) if g!=u else 0 for g,u in zip(game,guess)]

def by_length(arr):
    names=["One","Two","Three","Four","Five","Six","Seven","Eight","Nine"]
    filtered=sorted([x for x in arr if 1<=x<=9], reverse=True)
    return [names[x-1] for x in filtered]

def multiply(a, b):
    return (abs(a)%10)*(abs(b)%10)

def intersection(interval1, interval2):
    lo=max(interval1[0], interval2[0]); hi=min(interval1[1], interval2[1])
    length=hi-lo
    if lo>hi: return "NO"
    if length<2: return "NO"
    # prime check
    is_p=all(length%i!=0 for i in range(2,int(length**0.5)+1))
    return "YES" if is_p else "NO"

def any_int(x, y, z):
    if not all(isinstance(v,int) and not isinstance(v,bool) for v in (x,y,z)): return False
    return x==y+z or y==x+z or z==x+y

def maximum(arr, k):
    return sorted(arr)[-k:] if k>0 else []
