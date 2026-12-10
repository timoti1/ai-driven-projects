def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])

def filter_by_prefix(strings, prefix):
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string):
    groups = []
    depth = 0
    current = []
    for ch in paren_string:
        if ch == ' ':
            continue
        current.append(ch)
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if depth == 0:
            groups.append(''.join(current))
            current = []
    return groups

def strlen(string):
    return len(string)

def sorted_list_sum(lst):
    even = [s for s in lst if len(s) % 2 == 0]
    return sorted(even, key=lambda s: (len(s), s))

def sum_product(numbers):
    s = sum(numbers)
    p = 1
    for x in numbers:
        p *= x
    return (s, p)

def rescale_to_unit(numbers):
    mn = min(numbers)
    mx = max(numbers)
    return [(x - mn) / (mx - mn) for x in numbers]

def factorize(n):
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors

def next_smallest(lst):
    uniq = sorted(set(lst))
    return uniq[1] if len(uniq) >= 2 else None

def sum_to_n(n):
    return n * (n + 1) // 2

def mean_absolute_deviation(numbers):
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)

def filter_by_substring(strings, substring):
    return [s for s in strings if substring in s]

def Strongest_Extension(class_name, extensions):
    best = None
    best_strength = None
    for ext in extensions:
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        strength = cap - sm
        if best_strength is None or strength > best_strength:
            best_strength = strength
            best = ext
    return f"{class_name}.{best}"

def sort_array(array):
    arr = list(array)
    if len(arr) < 2:
        return arr
    if (arr[0] + arr[-1]) % 2 == 1:
        return sorted(arr)
    return sorted(arr, reverse=True)

def get_odd_collatz(n):
    seen = set()
    while n != 1:
        if n % 2 == 1:
            seen.add(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    seen.add(1)
    return sorted(seen)

def get_closest_vowel(word):
    vowels = 'aeiouAEIOU'
    for i in range(len(word) - 1, -1, -1):
        if word[i] in vowels and i > 0 and i < len(word) - 1:
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
                return word[i]
    return ""

def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    decoded = []
    for g in groups:
        if len(g) == 3:
            decoded.append(g[-1] + g[:-1])
        else:
            decoded.append(g)
    return "".join(decoded)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += f" {op} {val}"
    return eval(expr)

def fib4(n):
    if n == 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 2
    if n == 3:
        return 0
    a, b, c, d = 0, 0, 2, 0
    for i in range(4, n + 1):
        a, b, c, d = b, c, d, a + b + c + d
    return d

def string_to_md5(text):
    import hashlib
    if text == "":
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
    s = 0
    for x in arr:
        s += abs(x)
        prod *= (1 if x > 0 else (-1 if x < 0 else 0))
    return s * prod

def valid_date(date):
    import re
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", date)
    if not m:
        return False
    month = int(m.group(1))
    day = int(m.group(2))
    if month < 1 or month > 12:
        return False
    if month == 2:
        max_day = 29
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 31
    if day < 1 or day > max_day:
        return False
    return True

def fibfib(n):
    if n == 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 1
    a, b, c = 0, 0, 1
    for i in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c

def count_distinct_characters(string):
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    def balanced(s):
        d = 0
        for ch in s:
            d += 1 if ch == '(' else -1
            if d < 0:
                return False
        return d == 0
    a, b = lst
    return 'Yes' if (balanced(a + b) or balanced(b + a)) else 'No'

def parse_music(music_string):
    result = []
    for tok in music_string.split():
        if tok == 'o':
            result.append(4)
        elif tok == 'o|':
            result.append(2)
        elif tok == '.|':
            result.append(1)
    return result

def filter_integers(values):
    return [v for v in values if isinstance(v, int)]

def digits(n):
    prod = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            prod *= d
            found = True
    return prod if found else 0

def encode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
