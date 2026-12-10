def reverse_delete(s,c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])

def filter_by_prefix(strings, prefix):
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string):
    res = []
    cur = ""
    depth = 0
    for ch in paren_string:
        if ch.isspace():
            continue
        cur += ch
        if ch == '(':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                res.append(cur)
                cur = ""
    return res

def strlen(string):
    return len(string)

def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))

def sum_product(numbers):
    return (sum(numbers), eval("*".join(map(str, numbers)) if numbers else "1"))

def rescale_to_unit(numbers):
    lo, hi = min(numbers), max(numbers)
    return [(x - lo) / (hi - lo) for x in numbers]

def factorize(n):
    res = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            res.append(d)
            n //= d
        d += 1
    if n > 1:
        res.append(n)
    return res

def next_smallest(lst):
    s = sorted(set(lst))
    return s[1] if len(s) >= 2 else None

def sum_to_n(n):
    return n * (n + 1) // 2

def mean_absolute_deviation(numbers):
    m = sum(numbers) / len(numbers)
    return sum(abs(x - m) for x in numbers) / len(numbers)

def filter_by_substring(strings, substring):
    return [s for s in strings if substring in s]

def Strongest_Extension(class_name, extensions):
    def strength(e):
        return sum(1 for c in e if c.isupper()) - sum(1 for c in e if c.islower())
    best = max(extensions, key=strength)
    return class_name + "." + best

def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)

def get_odd_collatz(n):
    res = []
    while True:
        if n % 2 == 1:
            res.append(n)
        if n == 1:
            break
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(res)

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels:
            if i + 1 < len(word) and word[i + 1] not in vowels:
                if word[i - 1] not in vowels:
                    return word[i]
    return ""

def encode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
    return eval(expr)

def fib4(n):
    a, b, c, d = 0, 0, 2, 0
    if n == 0:
        return a
    if n == 1:
        return b
    if n == 2:
        return c
    if n == 3:
        return d
    for _ in range(4, n + 1):
        a, b, c, d = b, c, d, a + b + c + d
    return d

def string_to_md5(text):
    import hashlib
    if not text:
        return None
    return hashlib.md5(text.encode()).hexdigest()

def below_zero(operations):
    bal = 0
    for op in operations:
        bal += op
        if bal < 0:
            return True
    return False

def prod_signs(arr):
    if not arr:
        return None
    prod = 1
    for x in arr:
        prod *= (x > 0) - (x < 0)
    return prod * sum(abs(x) for x in arr)

def valid_date(date):
    import re
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", date)
    if not m:
        return False
    mm, dd, yyyy = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if mm < 1 or mm > 12:
        return False
    if dd < 1 or dd > 31:
        return False
    if mm in (4, 6, 9, 11) and dd > 30:
        return False
    if mm == 2 and dd > 29:
        return False
    return True

def fibfib(n):
    a, b, c = 0, 0, 1
    if n == 0:
        return a
    if n == 1:
        return b
    if n == 2:
        return c
    for _ in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c

def count_distinct_characters(string):
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            bal += 1 if ch == '(' else -1
            if bal < 0:
                return False
        return bal == 0
    return "Yes" if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else "No"

def parse_music(music_string):
    res = []
    for tok in music_string.split():
        if tok == 'o':
            res.append(4)
        elif tok == 'o|':
            res.append(2)
        else:
            res.append(1)
    return res

def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]

def digits(n):
    res = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            res *= d
            found = True
    return res if found else 0
