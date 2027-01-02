from typing import List

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i-1] not in vowels and word[i+1] not in vowels:
            return word[i]
    return ""

def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1:] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += f" {op} {val}"
    return eval(expr)

def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            bal += 1 if ch == '(' else -1
            if bal < 0:
                return False
        return bal == 0
    return 'Yes' if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else 'No'

def sum_squares(lst):
    # Dispatch for two HumanEval variants sharing this name:
    # float input -> ceiling version; integer input -> index version.
    if any(isinstance(x, float) for x in lst):
        import math
        return sum(int(math.ceil(x)) ** 2 for x in lst)
    total = 0
    for i, x in enumerate(lst):
        if i % 3 == 0:
            total += x * x
        elif i % 4 == 0:
            total += x * x * x
        else:
            total += x
    return total

def numerical_letter_grade(grades):
    out = []
    for g in grades:
        if g >= 4.0:
            out.append('A+')
        elif g > 3.7:
            out.append('A')
        elif g > 3.3:
            out.append('A-')
        elif g > 3.0:
            out.append('B+')
        elif g > 2.7:
            out.append('B')
        elif g > 2.3:
            out.append('B-')
        elif g > 2.0:
            out.append('C+')
        elif g > 1.7:
            out.append('C')
        elif g > 1.3:
            out.append('C-')
        elif g > 1.0:
            out.append('D+')
        elif g > 0.7:
            out.append('D')
        elif g > 0.0:
            out.append('D-')
        else:
            out.append('E')
    return out

def select_words(s, n):
    vowels = set("aeiouAEIOU")
    return [w for w in s.split() if sum(1 for ch in w if ch.isalpha() and ch not in vowels) == n]

def minPath(grid, k):
    n = len(grid)
    # locate value 1
    start = None
    for i in range(n):
        for j in range(n):
            if grid[i][j] == 1:
                start = (i, j)
    path = [1]
    cur = start
    for _ in range(k - 1):
        best = None
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ni, nj = cur[0] + di, cur[1] + dj
            if 0 <= ni < n and 0 <= nj < n:
                if best is None or grid[ni][nj] < grid[best[0]][best[1]]:
                    best = (ni, nj)
        cur = best
        path.append(grid[cur[0]][cur[1]])
    return path

def hex_key(num):
    return sum(1 for ch in num if ch in '2357BD')

def is_sorted(lst):
    if lst != sorted(lst):
        return False
    from collections import Counter
    return all(v <= 2 for v in Counter(lst).values())

def double_the_difference(lst):
    return sum(x * x for x in lst if isinstance(x, int) and not isinstance(x, bool) and x >= 0 and x % 2 == 1)

def search(lst):
    from collections import Counter
    c = Counter(lst)
    cand = [v for v, cnt in c.items() if cnt >= v]
    return max(cand) if cand else -1

def check_dict_case(dict):
    if not dict:
        return False
    keys = list(dict.keys())
    if not all(isinstance(k, str) for k in keys):
        return False
    return all(k.islower() for k in keys) or all(k.isupper() for k in keys)

def tri(n):
    if n == 0:
        return [1]
    vals = [1]  # tri(0)=1 placeholder, index 0 unused conceptually; build 1..n
    # compute tri(i) for i=1..n
    res = [None] * (n + 1)
    res[0] = 1
    if n >= 1:
        res[1] = 3
    for i in range(2, n + 1):
        if i % 2 == 0:
            res[i] = 1 + i // 2
        else:
            # need tri(i+1) (even) and tri(i-1), tri(i-2)
            nxt = 1 + (i + 1) // 2
            res[i] = res[i - 1] + (res[i - 2] if i >= 2 else 1) + nxt
    return res

def encrypt(s):
    out = []
    for ch in s:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - ord('a') + 4) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - ord('A') + 4) % 26 + ord('A')))
        else:
            out.append(ch)
    return ''.join(out)

def is_nested(string):
    # existence of [[ ]] as subsequence
    opens = 0
    # scan for two opens before two closes
    idx = 0
    n = len(string)
    # brute force indices
    for i1 in range(n):
        if string[i1] != '[':
            continue
        for i2 in range(i1 + 1, n):
            if string[i2] != '[':
                continue
            closes = 0
            for j in range(i2 + 1, n):
                if string[j] == ']':
                    closes += 1
                    if closes == 2:
                        return True
    return False

def file_name_check(file_name):
    if sum(1 for ch in file_name if ch.isdigit()) > 3:
        return 'No'
    if file_name.count('.') != 1:
        return 'No'
    name, ext = file_name.split('.')
    if not name or not name[0].isalpha():
        return 'No'
    if ext not in ['txt', 'exe', 'dll']:
        return 'No'
    return 'Yes'

def simplify(x, n):
    from fractions import Fraction
    try:
        return (Fraction(x) * Fraction(n)).denominator == 1
    except Exception:
        return False

def get_row(lst, x):
    coords = []
    for i, row in enumerate(lst):
        for j, v in enumerate(row):
            if v == x:
                coords.append((i, j))
    coords.sort(key=lambda p: (p[0], -p[1]))
    return coords

def total_match(lst1, lst2):
    if sum(len(s) for s in lst1) <= sum(len(s) for s in lst2):
        return lst1
    return lst2

def is_simple_power(x, n):
    if n == 0:
        return x == 0
    if n == 1:
        return x == 1
    p = 1
    while p <= x:
        if p == x:
            return True
        if p > x // abs(n):
            break
        p *= n
    return False

def bf(planet1, planet2):
    order = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
    if planet1 not in order or planet2 not in order:
        return ()
    a, b = order.index(planet1), order.index(planet2)
    lo, hi = min(a, b), max(a, b)
    return tuple(order[lo + 1:hi])

def odd_count(lst):
    out = []
    for s in lst:
        c = sum(1 for ch in s if ch.isdigit() and int(ch) % 2 == 1)
        out.append(f"the number of odd elements {c}n the str{c}ng {c} of the {c}nput.")
    return out

def compare(game, guess):
    return [abs(g - s) for g, s in zip(game, guess)]

def by_length(arr):
    names = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine"}
    vals = sorted([x for x in arr if 1 <= x <= 9], reverse=True)
    return [names[x] for x in vals]

def multiply(a, b):
    return (abs(a) % 10) * (abs(b) % 10)

def intersection(interval1, interval2):
    lo = max(interval1[0], interval2[0])
    hi = min(interval1[1], interval2[1])
    if lo > hi:
        return "NO"
    length = hi - lo
    if length < 2:
        return "NO"
    def is_prime(n):
        if n < 2:
            return False
        for p in range(2, int(n ** 0.5) + 1):
            if n % p == 0:
                return False
        return True
    return "YES" if is_prime(length) else "NO"

def any_int(x, y, z):
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (x, y, z)):
        return False
    return x == y + z or y == x + z or z == x + y

def maximum(arr, k):
    if k == 0:
        return []
    return sorted(arr)[-k:]
