
def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    n = len(word)
    for i in range(n - 2, 0, -1):
        if word[i] in vowels:
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
                return word[i]
    return ""

def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = ""
    for i, op in enumerate(operator):
        expr += str(operand[i]) + op
    expr += str(operand[-1])
    return eval(expr)

def match_parens(lst):
    def good(s):
        c = 0
        for ch in s:
            c += 1 if ch == '(' else -1
            if c < 0:
                return False
        return c == 0
    return 'Yes' if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else 'No'

def sum_squares(lst):
    import math
    return sum(math.ceil(x) ** 2 for x in lst)

def numerical_letter_grade(grades):
    out = []
    for g in grades:
        if g == 4.0:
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
    if not s:
        return []
    vowels = "aeiouAEIOU"
    return [w for w in s.split() if sum(1 for c in w if c not in vowels) == n]

def minPath(grid, k):
    n = len(grid)
    flat = sorted((grid[i][j], i, j) for i in range(n) for j in range(n))
    val, r, c = flat[0]
    path = [val]
    while len(path) < k:
        best = None
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                if best is None or grid[nr][nc] < grid[best[0]][best[1]]:
                    best = (nr, nc)
        r, c = best
        path.append(grid[r][c])
    return path

def hex_key(num):
    return sum(1 for ch in num if ch in "2357BD")

def is_sorted(lst):
    from collections import Counter
    for i in range(1, len(lst)):
        if lst[i] < lst[i - 1]:
            return False
    return all(v <= 2 for v in Counter(lst).values())

def double_the_difference(lst):
    total = 0
    for x in lst:
        if isinstance(x, (int, float)) and int(x) == x and x >= 0 and x % 2 == 1:
            total += x * x
    return total

def search(lst):
    from collections import Counter
    c = Counter(lst)
    return max((v for v, cnt in c.items() if cnt >= v), default=-1)

def check_dict_case(dict):
    if not dict:
        return False
    keys = list(dict.keys())
    if not all(isinstance(k, str) for k in keys):
        return False
    if all(k.islower() for k in keys) or all(k.isupper() for k in keys):
        return True
    return False

def tri(n):
    arr = [1, 3]
    for i in range(2, n + 1):
        if i % 2 == 0:
            arr.append(1 + i // 2)
        else:
            arr.append(arr[i - 1] + arr[i - 2] + 1 + (i + 1) // 2)
    return arr[:n + 1]

def encrypt(s):
    import string
    low = string.ascii_lowercase
    up = string.ascii_uppercase
    out = []
    for ch in s:
        if ch in low:
            out.append(low[(low.index(ch) + 4) % 26])
        elif ch in up:
            out.append(up[(up.index(ch) + 4) % 26])
        else:
            out.append(ch)
    return "".join(out)

def is_nested(string):
    n = len(string)
    for i in range(n - 1):
        if string[i] == '[' and string[i + 1] == '[':
            for j in range(i + 2, n - 1):
                if string[j] == ']' and string[j + 1] == ']':
                    return True
    return False

def file_name_check(file_name):
    if sum(1 for c in file_name if c.isdigit()) > 3:
        return 'No'
    if file_name.count('.') != 1:
        return 'No'
    pre, post = file_name.split('.')
    if not pre or not pre[0].isalpha():
        return 'No'
    if post not in ('txt', 'exe', 'dll'):
        return 'No'
    return 'Yes'

def simplify(x, n):
    xn, xd = map(int, x.split('/'))
    nn, nd = map(int, n.split('/'))
    return (xn * nn) % (xd * nd) == 0

def get_row(lst, x):
    return [(i, j) for i, row in enumerate(lst)
            for j in sorted((j for j, v in enumerate(row) if v == x), reverse=True)]

def total_match(lst1, lst2):
    def total(lst):
        return sum(len(s) for s in lst)
    return lst1 if total(lst1) <= total(lst2) else lst2

def is_simple_power(x, n):
    if n == 1:
        return x == 1
    if x == 1:
        return True
    while x % n == 0:
        x //= n
    return x == 1

def bf(planet1, planet2):
    planets = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
    if planet1 not in planets or planet2 not in planets:
        return ()
    i, j = sorted((planets.index(planet1), planets.index(planet2)))
    return tuple(planets[i + 1:j])

def odd_count(lst):
    out = []
    for s in lst:
        c = str(sum(1 for ch in s if int(ch) % 2 == 1))
        out.append("the number of odd elements " + c + "n the str" + c + "ng " + c +
                   " of the " + c + "nput.")
    return out

def compare(game, guess):
    return [0 if g == s else abs(s - g) for s, g in zip(game, guess)]

def by_length(arr):
    names = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]
    sel = sorted([x for x in arr if 1 <= x <= 9], reverse=True)
    return [names[x] for x in sel]

def multiply(a, b):
    return (abs(a) % 10) * (abs(b) % 10)

def intersection(interval1, interval2):
    def is_prime(m):
        if m < 2:
            return False
        i = 2
        while i * i <= m:
            if m % i == 0:
                return False
            i += 1
        return True
    lo = max(interval1[0], interval2[0])
    hi = min(interval1[1], interval2[1])
    if lo > hi:
        return "NO"
    return "YES" if is_prime(hi - lo + 1) else "NO"

def any_int(x, y, z):
    if not all(isinstance(v, int) for v in (x, y, z)):
        return False
    return x + y == z or x + z == y or y + z == x

def maximum(arr, k):
    return sorted(arr, reverse=True)[:k]
